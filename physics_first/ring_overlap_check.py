"""Water occupancy in the isolated ring. Reads archived fields and material paths only."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from . import ring_overlap as geo
from .axis_ring import GAMMA, NU
from .ring_concentration import FRACTIONS
from .ring_contour import periodic_derivative
from .ring_material import geometry, ratio, track
from .ring_material_check import load
from .ring_radius import require, within
from .ring_snapshots import HIGH, LOW, SampledSection
from .ring_snapshots_check import DATA, PHASES, STEP, check_archive, passed, rows, write_csv


def table(relpath):
    records = rows(DATA/relpath)
    result = {(int(x['frame']), float(x['fraction'])): {k: float(v) for k, v in x.items()}
              for x in records}
    require(len(records) == 123 and set(result) == {(j, f) for j in range(41) for f in FRACTIONS},
            'invalid reference table')
    return result


def inputs():
    for manifest in ('r342/resources.txt', 'r343/inputs.sha256'):
        count = 0
        for line in (DATA/manifest).read_text().splitlines():
            digest, _, path = line.partition('  ')
            if len(digest) == 64 and path:
                require(hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest,
                        f'changed input {path}')
                count += 1
        require(count >= 12, 'incomplete input manifest')
    fixed, controls, seeds, source = load()
    centers = check_archive()[3]
    with np.load(DATA/'r342/paths.npz') as archive:
        require(np.array_equal(archive['time_s'], np.arange(41)*STEP)
                and np.array_equal(archive['fractions'], FRACTIONS), 'wrong paths')
        loops = archive['loops_m']
        require(loops.shape == (41, 3, 256, 2) and np.array_equal(loops[0], seeds['primary']),
                'wrong release')
    require(controls['nu'] == 1.003395e-6 and controls['gamma'] == .0036, 'wrong ring')
    return fixed, seeds, source, centers, loops


def path_displacements(seeds, source, loops):
    """Whole-loop error can hide opposite displacements. Compare the actual labels too."""
    r, z, frames, markers = source

    def variant(*, seed='primary', phase=(0, 0), spacing=1, rounding=None, **options):
        i, k = phase
        samples = frames[:, :2, i::spacing, k::spacing]
        if rounding is not None:
            samples = np.nextafter(samples, np.float32(rounding))
        start = np.vstack([markers[0], seeds[seed].reshape(-1, 2)])

        def validate(points):
            geometry(points[6:].reshape(3, 256, 2), points[1])

        path = track(r[i::spacing], z[k::spacing], samples, start, STEP,
                     validate=validate, **options)
        other = np.array([x[6:] for x in path]).reshape(loops.shape)
        return np.linalg.norm(other-loops, axis=-1).max(axis=-1)

    def worst(cases):
        return np.max(list(cases), axis=0)

    return dict(cubic=variant(degree=3), linear=variant(linear=True),
                cadence=variant(stride=2), steps=variant(steps=2),
                seed=worst(variant(seed=s) for s in ('plus', 'minus')),
                precision=worst(variant(rounding=v) for v in (np.inf, -np.inf)),
                sampling=worst(variant(phase=p, spacing=2) for p in PHASES))


def field_variants(r, z, w, center):
    return dict(cubic=[SampledSection(r, z, w, center, 3)],
                precision=[SampledSection(r, z, np.nextafter(w, np.float32(v)), center)
                           for v in (np.inf, -np.inf)],
                sampling=[SampledSection(r[i::2], z[k::2], w[i::2, k::2], center)
                          for i, k in PHASES])


def field_changes(variants, shape, primary, fraction, checks):
    """Change the fixed boundary and the integrand separately on the same rays."""
    angles = shape.fixed.x[:-1]
    rays = geo.directions(angles).T
    radius = shape.fixed(angles)
    names = dict(cubic=['cubic'], precision=['up', 'down'],
                 sampling=[f'coarse{i}{k}' for i, k in PHASES])
    shifts, flux = {}, {}
    for key, fields in variants.items():
        distances, differences = [], []
        for section, name in zip(fields, names[key], strict=True):
            alternative = section.solve(fraction)
            within(alternative['area_mm2']/checks[name]-1, 1e-10, 'changed R340 variation')
            other = section.cut(alternative['level_s'], rays)
            distances.append(np.max(abs(other-radius)))
            result = geo.integrate(shape, section.field)
            differences.append(np.max(abs(result[:, 2]-primary[:, 2])))
        shifts[key] = max(distances)
        flux[key] = max(differences)
    return shifts, flux


def values(row, suffix=''):
    return np.array([row[key+suffix] for key in geo.MEASURES])


def named(vector, prefix):
    return {prefix+'_'+k: v for k, v in zip(geo.MEASURES, vector, strict=True)}


def describe(matrix, names=geo.PARTS):
    result = {}
    for prefix, vector in zip(names, matrix, strict=True):
        result.update(named(vector, prefix))
    return result


def sensitivity(section, shape, parts, green_parts, residual, scale, shifts, path,
                fixed, material, inherited, root_error, variations, flux):
    """One envelope per measure, applied in full to each piece and summed for differences."""
    t = shape.fixed.x[:-1]
    rho = shape.fixed(t)
    rim = section.center+rho[:, None]*geo.directions(t)
    perimeter = geo.TURN*np.mean(np.linalg.norm(periodic_derivative(rim), axis=1))
    weights = np.array([1., section.field.get_knots()[0][-1],
                        np.max(abs(section.field.get_coeffs()))])

    def strip(length, shift):
        return (length*shift+np.pi*shift**2)*weights

    charges = dict(floor=1e-6*scale, green=np.max(abs(parts-green_parts), axis=0),
                   reference=np.sum(abs(residual), axis=0),
                   r342=values(inherited, '_error'),
                   r340=weights*scale[0]*fixed['area_error_pp']/100)
    for key, measurement in variations.items():
        charges[key] = np.max(abs(parts-measurement), axis=0)
    for key, shift in shifts.items():
        charges['fixed_'+key] = strip(perimeter, shift)
        charges['field_'+key] = np.array([0., 0., flux[key]])
    for key, shift in path.items():
        charges['path_'+key] = strip(material['perimeter'], shift)
    # Charge an entire sector of the largest observed radial strip per crossing.
    m = shape.material(t)
    angle = 2*root_error/min(m.min(), rho.min())
    charges['crossing'] = weights*len(shape.roots)*angle*np.max(abs(m*m-rho*rho))/2
    total = np.sum(list(charges.values()), axis=0)
    require(np.isfinite(total).all() and np.min(list(charges.values())) >= 0,
            'invalid overlap sensitivity')
    record = named(total, 'error')
    for name, value in charges.items():
        record.update(named(value, name))
    return record, total


def measure(index, section, rim, variants, paths, fixed, material, inherited, checks, scale):
    key = index['frame'], index['fraction']
    release = key[0] == 0
    level = fixed['level_s']
    require(level == checks['level_s'] and LOW < level/section.scale < HIGH, 'invalid level')
    shifted = geo.points_on_level(section, level)
    reference = np.array([fixed['area_mm2']*1e-6, geo.fixed_volume(shifted, section.center),
                          checks['flux']])
    within(reference[2]/GAMMA-key[1], 1e-9, 'wrong fixed circulation')
    shape = geo.intersect(section, level, rim, release=release)
    parts = geo.integrate(shape, section.field)
    green, other = geo.green(section, level, rim, shifted, release=release)
    points = shape.points()
    error = geo.compare_roots(points, other)
    residual = geo.closure(parts, green, values(material), reference, scale)
    crossing_rows = []
    for theta, point in zip(shape.roots, points, strict=True):
        match = other[np.linalg.norm(other-point, axis=1).argmin()]
        crossing_rows.append(dict(**index, angle=theta, r_m=point[0], z_m=point[1],
                                  label_r_m=match[0], label_z_m=match[1]))

    changes = dict(angular=geo.integrate(shape, section.field, angular=4),
                   radial=geo.integrate(shape, section.field, radial=12))
    shifts = dict(arc_m=error)
    for label, vertices, rays in (('labels', rim[::2], 512), ('rays', rim, 256)):
        alternative = geo.intersect(section, level, vertices, release=release, count=rays)
        shifts[label+'_m'] = geo.compare_roots(points, alternative.points())
        changes[label] = geo.integrate(alternative, section.field)
    distances, flux = field_changes(variants, shape, parts, key[1], checks)
    charges, total = sensitivity(section, shape, parts, green, residual, scale, distances,
                                 paths, fixed, material, inherited, max(shifts.values()),
                                 changes, flux)
    audit = dict(**index, crossings=len(points), **shifts, fixed_volume=reference[1],
                 **describe(residual, ('material_sum', 'fixed_sum', 'net')),
                 **describe(parts-green, ['arc_'+k for k in geo.PARTS]))
    audit.update({'fixed_'+k+'_m': v for k, v in distances.items()})
    audit.update({'path_'+k+'_m': v for k, v in paths.items()})
    return parts, total, audit, dict(**index, **charges), crossing_rows


def summarize(index, parts, errors, base, initial_errors, material, inherited):
    common, outside, added = parts[:, 1]
    row = dict(index)

    def record(label, x, e, denominator, uncertainty, offset=0.):
        value, error = ratio(x, e, denominator, uncertainty)
        row[label] = 100*(value-offset)
        row[label+'_error'] = 100*error

    # Retention is tested as a change from the known 100% coincidence at release.
    e = errors[1]
    record('retained_change', common, e, base[1], initial_errors[1], 1.)
    record('outside', outside, e, base[1], initial_errors[1])
    record('other', added, e, common+added, 2*e)
    record('present_change', common, e, common+outside, 2*e, 1.)
    drift, uncertainty = ratio(material['volume'], inherited['volume_error'],
                               base[1], initial_errors[1])
    within((row['retained_change']+row['outside'])/100-(drift-1),
           (row['retained_change_error']+row['outside_error'])/100+uncertainty, 'volume sum')
    within(row['retained_change']-row['present_change'],
           row['retained_change_error']+row['present_change_error'], 'retention denominators')
    for k, name in enumerate(geo.MEASURES):
        for label, value, factor in (('material_only', parts[1, k], 1),
                                     ('fixed_only', parts[2, k], 1),
                                     ('net', parts[2, k]-parts[1, k], 2)):
            record(label+'_'+name, value, factor*errors[k], base[k], initial_errors[k])
    return row


def decisions(history):
    require([row['frame'] for row in history[-3:]] == [38, 39, 40], 'wrong decision times')
    result = {}
    for key in history[-1]:
        if key.endswith('_error'):
            name = key[:-6]
            signs = [int(np.sign(row[name])) if passed(row[name], row[key]) else 0
                     for row in history[-3:]]
            result[name] = {3: 'positive', -3: 'negative'}.get(sum(signs), 'unresolved')
    return result


def run(directory):
    directory.mkdir(exist_ok=False)
    fixed, seeds, source, centers, loops = inputs()
    r, z, frames, _ = source
    material = table('r342/integrals.csv')
    inherited = table('r342/uncertainty.csv')
    checks = table('r340/checks.csv')
    path = path_displacements(seeds, source, loops)
    outputs = {name: [] for name in ('parts', 'checks', 'crossings', 'uncertainty', 'series')}
    controls = dict(gamma=GAMMA, nu=NU, last_three={})
    for j, (center, w) in enumerate(zip(centers, frames[:, 2], strict=True)):
        geometry(loops[j], center)
        geometry(loops[j, :, ::2], center)
        section = SampledSection(r, z, w, center)
        variants = field_variants(r, z, w, center)
        for i, f in enumerate(FRACTIONS):
            index = dict(frame=j, time_s=j*STEP, fraction=f)
            base = values(material[0, f])
            shifts = {k: v[j, i] for k, v in path.items()}
            parts, error, audit, charges, roots = measure(
                index, section, loops[j, i], variants, shifts, fixed[j, f], material[j, f],
                inherited[j, f], checks[j, f], base)
            series = summarize(index, parts, error, base, values(inherited[0, f], '_error'),
                               material[j, f], inherited[j, f])
            outputs['parts'].append(dict(**index, **describe(parts)))
            outputs['checks'].append(audit)
            outputs['crossings'].extend(roots)
            outputs['uncertainty'].append(charges)
            outputs['series'].append(series)
        print(f'Checked frame {j}/40', flush=True)
    for f in FRACTIONS:
        history = [x for x in outputs['series'] if x['fraction'] == f]
        controls['last_three'][f] = decisions(history)
        print(f, controls['last_three'][f], flush=True)
    for name, records in outputs.items():
        write_csv(directory/(name+'.csv'), records)
    (directory/'controls.json').write_text(json.dumps(controls, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
