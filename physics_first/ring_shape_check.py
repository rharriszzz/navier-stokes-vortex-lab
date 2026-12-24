"""Measure marked and fixed-circulation widths in 41 saved single-ring sections."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from . import ring_shape as shape
from .axis_ring import GAMMA, NU
from .ring_concentration import FRACTIONS
from .ring_material import geometry, inside, track
from .ring_overlap_check import field_variants, inputs, table
from .ring_radius import NU as RELEASE_NU, require, within
from .ring_snapshots import Rule, SampledSection, quadrature, spline
from .ring_snapshots_check import DATA, OFFSET, PHASES, STEP, rows, write_csv
from .ring_spin import Reading
from .ring_width import principal, tensor

REGIONS = ('marked', 'fixed')
RAYS = quadrature(1, 256)[0]
COMPONENTS = ('xx', 'xy', 'yy')


def verify():
    manifest = (DATA/'r348/inputs.sha256').read_text().splitlines()
    require(len(manifest) == 26, 'incomplete R348 manifest')
    for line in manifest:
        digest, name = line.split()
        require(hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name)
    reference = {}
    for row in rows(DATA/'r347/rates.csv'):
        if row['case'] == 'isolated' and row['gap_mm'] == '8.0':
            keys = [field.removeprefix('error_') for field in row if field.startswith('error_')]
            reference[float(row['fraction']), row['region']] = {
                key: Reading(float(row[key]), float(row['error_'+key])) for key in keys}
    require(len(reference) == 6 and NU == 1.003395e-6 and RELEASE_NU == 1.0034e-6,
            'release reference')
    return reference


def rim(section, level):
    return section.center+(section.cut(level, RAYS)*RAYS).T


def alternatives(r, z, w, center):
    base = SampledSection(r, z, w, center, offsets=((0., 0.), OFFSET))
    variants = field_variants(r, z, w, center)
    cases = [('origin', 'origin', base.displaced(1), Rule()),
             ('level', 'level', base, Rule(tolerance=1e-7)),
             ('flux_radial', 'radial', base, Rule(radial=12)),
             ('flux_angles', 'angular', base, Rule(angular=64))]
    columns = dict(cubic=['cubic'], precision=['up', 'down'],
                   sampling=[f'coarse{i}{k}' for i, k in PHASES])
    for key, fields in variants.items():
        cases.extend((key, name, field, Rule())
                     for name, field in zip(columns[key], fields, strict=True))
    return base, cases


def boundaries(base, cases, f, check, velocity):
    """Use the saved level. Perturb only the auxiliary measurements."""
    level = check['level_s']
    within(check['flux']/GAMMA-f, 1e-9, 'R340 flux')
    audit = base.independent(check, velocity, f)
    for name, val in audit.items():
        within(val-check[name], 1e-10, 'R340 '+name)
    mismatch = abs(check['flux']/GAMMA-f)+sum(
        abs(check[key]-check['flux'])/GAMMA for key in ('green_flux', 'loop'))
    variants = {}
    for key, name, field, rule in cases:
        solution = field.solve(f, rule)
        within(solution['area_mm2']/check[name]-1, 1e-10, 'R340 '+name)
        variants.setdefault(key, []).append(rim(field, solution['level_s']))
    variants['seed'] = [rim(base, base.solve(f+s*mismatch)['level_s']) for s in (-1, 1)]
    return rim(base, level), variants


def path_variants(source, seeds, release):
    """Reapply R342 offline velocity variations. Also change only the initial geometry."""
    r, z, frames, markers = source

    def path(start=seeds['primary'], phase=(0, 0), stride=1, rounding=None, **options):
        i, k = phase
        velocity = frames[:, :2, i::stride, k::stride]
        if rounding is not None:
            velocity = np.nextafter(velocity, np.float32(rounding))
        initial = np.vstack([markers[0], start.reshape(-1, 2)])

        def validate(points):
            geometry(points[6:].reshape(3, 256, 2), points[1])

        points = track(r[i::stride], z[k::stride], velocity, initial, STEP,
                       validate=validate, **options)
        return np.array([p[6:].reshape(3, 256, 2) for p in points])

    paths = dict(cubic=[path(degree=3)], linear=[path(linear=True)], cadence=[path(stride=2)],
                 steps=[path(steps=2)], seed=[path(seeds[s]) for s in ('minus', 'plus')],
                 precision=[path(rounding=v) for v in (np.inf, -np.inf)],
                 sampling=[path(phase=p, stride=2) for p in PHASES])
    for name in release[0]:
        if name == 'seed':
            continue
        starts = zip(*(variants[name] for variants in release), strict=True)
        paths['initial_'+name] = [path(np.array(start)) for start in starts]
    return paths


def record(values):
    out = {}
    for key, entry in values.items():
        out[key] = entry.value
        out['error_'+key] = entry.error
    return out


def measure(tag, vertices, center, variants, ref_area, release, logs, *, cut=None, marker=0.):
    main = shape.green(vertices)
    other, budget = shape.polar_check(vertices, center, cut)
    mismatch = main[0]-ref_area
    within(mismatch/ref_area, 1e-8, 'archived area')
    budget.update(floor=np.full(6, shape.FLOOR), archive=np.r_[abs(mismatch), np.zeros(5)])
    if tag['frame'] == 0:
        diff = np.array([abs(x-release[k].value)+release[k].error
                         for k, x in zip(shape.TERMS, main, strict=True)])
        within(diff, 1e-5, 'R347 initial moments')
        budget['release'] = diff
    if cut is None:
        budget['marker'] = shape.marker_strip(vertices, main, marker)
    variants['labels'] = [vertices[::2], vertices[1::2]]
    for key, rims in variants.items():
        budget[key] = np.max([abs(shape.green(v)-main) for v in rims], axis=0)
    total = np.sum(list(budget.values()), axis=0)
    results, eps = shape.describe(main, total)
    logs['moments'].append(dict(**tag, **record(results), epsilon=eps, area_residual=mismatch,
                                **{'disk_'+k: x for k, x in zip(shape.TERMS, other, strict=True)}))
    for name, values in budget.items():
        entries = dict(zip(shape.TERMS, values, strict=True))
        logs['uncertainty'].append(dict(**tag, source=name, **entries))
    return results


def adjusted(reference, region):
    """Odd in z for transport, even for diffusion. Only fixed diagonals scale."""
    result = {}
    for key in COMPONENTS:
        scale = NU/RELEASE_NU if region == 'fixed' and key != 'xy' else 1.
        result['d'+key] = reference['d'+key]*Reading(scale, 0.)
    return result


def early(tag, history, reference, logs):
    rate = adjusted(reference, tag['region'])
    for key in COMPONENTS:
        target = rate['d'+key]
        entries = [row['c'+key] for row in history]
        fine, middle, coarse = [shape.forward(entries, n, STEP) for n in (1, 2, 4)]
        interval = abs(middle.value-fine.value)
        residual = fine-target
        residual = Reading(residual.value, residual.error+interval)
        logs['rates'].append(dict(**tag, entry=key, interval=interval, sign=shape.sign(residual),
                                  **record(dict(reference=reference['d'+key], adjusted=target,
                                                fine=fine, middle=middle, coarse=coarse,
                                                residual=residual))))
    # Compare finite changes to eigenvalues of the full linearized tensor, never
    # extrapolate an eigenvalue slope through a rotation of the principal axes.
    c0, eps = tensor(reference, 'c')
    derivative, eta = tensor(rate, 'd')
    predicted = principal(c0+STEP*derivative, derivative, eps+STEP*eta, eta)
    require('angle' in predicted, 'unresolved linearized direction')
    values = dict(gap=reference['gap'], shear=rate['dxy']*Reading(STEP, 0.))
    values['ratio'] = values['shear']/values['gap']
    for key in ('minor', 'major', 'angle'):
        if key == 'angle':
            observed = shape.turn(history[0][key], history[1][key])
            linear = shape.turn(reference[key], predicted[key])
        else:
            observed = history[1][key]-history[0][key]
            linear = predicted[key]-reference[key]
        values[key+'_observed'] = observed
        values[key+'_linear'] = linear
        values[key+'_residual'] = observed-linear
    logs['first'].append(dict(**tag, **record(values)))


def summarize(history, reference, logs):
    decisions = {}
    for f in FRACTIONS:
        changes = {}
        for region in REGIONS:
            tag = dict(fraction=f, region=region)
            records = history[f, region]
            early(tag, records, reference[f, region], logs)
            changes[region] = list(shape.changes(records))
        changes['marked_minus_fixed'] = [
            {name: a[name]-b[name] for name in a}
            for a, b in zip(changes['marked'], changes['fixed'], strict=True)]
        decisions[f] = {}
        for region, series in changes.items():
            require(len(series) == 41, 'incomplete series')
            for j, row in enumerate(series):
                logs['series'].append(dict(frame=j, time_s=j*STEP, fraction=f, region=region,
                                           **record(row)))
            result = dict(last_three=shape.decide(series[-3:]))
            if region in REGIONS:
                result['first_flattening_frame'] = shape.flattening(series)
            decisions[f][region] = result
    return decisions


def run(directory):
    reference = verify()
    fixed, seeds, source, centers, loops = inputs()
    checks = table('r340/checks.csv')
    material = table('r342/integrals.csv')
    r, z, frames, _ = source
    directory.mkdir(exist_ok=False)
    logs = {name: [] for name in ('moments', 'uncertainty', 'series', 'rates', 'first')}
    history = {(f, name): [] for f in FRACTIONS for name in REGIONS}
    for j, (center, fields) in enumerate(zip(centers, frames, strict=True)):
        base, cases = alternatives(r, z, fields[2], center)
        velocity = tuple(spline(r, z, field) for field in fields[:2])
        outlines = [boundaries(base, cases, f, checks[j, f], velocity) for f in FRACTIONS]
        contours = np.array([item[0] for item in outlines])
        if j == 0:
            require(np.array_equal(contours, loops[0]), 'release labels')
            paths = path_variants(source, seeds, [item[1] for item in outlines])
        for group in (loops[j], contours):
            inside(group, r, z)
            for labels in (group, group[:, ::2], group[:, 1::2]):
                geometry(labels, center)
        for i, f in enumerate(FRACTIONS):
            tag = dict(frame=j, time_s=j*STEP, fraction=f)
            check = fixed[j, f]
            require(check['level_s'] == checks[j, f]['level_s'], 'R340 level')
            vertices, variations = outlines[i]
            history[f, 'fixed'].append(measure(
                dict(**tag, region='fixed'), vertices, center, variations,
                check['area_mm2'], reference[f, 'fixed'], logs,
                cut=lambda rays: base.cut(check['level_s'], rays)))
            variations = {name: [case[j, i] for case in group] for name, group in paths.items()}
            saved = material[j, f]
            history[f, 'marked'].append(measure(
                dict(**tag, region='marked'), loops[j, i], center, variations,
                1e6*saved['area'], reference[f, 'marked'], logs, marker=saved['marker']))
        print(f'Checked frame {j}/40', flush=True)
    decisions = summarize(history, reference, logs)
    for name, records in logs.items():
        write_csv(directory/(name+'.csv'), records)
    result = dict(gamma=GAMMA, nu=NU, release_nu=RELEASE_NU, decisions=decisions)
    (directory/'controls.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
