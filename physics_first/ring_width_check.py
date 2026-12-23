"""Compare material and fixed-circulation principal widths for the R339 releases."""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_contour import measure as contour_budget
from .ring_contour_check import FINE, VARIATIONS, resolved, verify
from .ring_exchange_check import SETTINGS, inputs as archive
from .ring_radius import A, FRACTIONS, GAMMA, GAPS, NU, Section, require, within
from .ring_radius_check import DiffusingColumn, EVIDENCE, read, save_json
from .ring_thresholds import write_csv
from .ring_width import FLOORS, PARTS, TERMS, boundary, measure, principal, widths


def inputs():
    for line in (EVIDENCE/'r347/inputs.sha256').read_text().splitlines():
        digest, path = line.split()
        require(sha256(Path(path).read_bytes()).hexdigest() == digest, path)
    budgets, fixed = archive()

    def key(r):
        return float(r['gap_mm']), r['case'], float(r['fraction'])

    water = {key(r): r for r in read('r345/rates.csv')}
    material = {(*key(r), r['origin'], r['resolution']): float(r['area_rate'])
                for r in read('r345/budgets.csv')}
    profiles = defaultdict(list)
    for r in read('r344/profiles.csv'):
        profiles[*key(r), r['origin']].append([float(r[k]) for k in
                                               ('x_mm', 'z_mm', 'water_mm_s', 'relative_mm_s')])
    require(water.keys() == fixed.keys() and len(material) == 264 and len(profiles) == 24
            and all(len(p) == 128 for p in profiles.values()), 'archive coverage')
    return budgets, fixed, water, material, profiles


def affine(axes, matrix, angle=.51):
    """Inclined ellipse with centroid drift and a uniform velocity gradient."""
    t = 2*np.pi*np.arange(128)/128
    rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    arm = (np.column_stack((np.cos(t), np.sin(t)))*axes) @ rotation.T
    normal = (np.column_stack((np.cos(t), np.sin(t)))*axes[::-1]) @ rotation.T
    normal *= 2*np.pi/len(t)
    center = np.array([1.3, -.8])
    drift = np.array([97., -26.])
    u = drift+arm @ matrix.T
    raw = boundary(center+arm, normal, (normal*u).sum(axis=1), np.zeros_like(t))
    area = np.pi*np.prod(axes)
    cov = (rotation*(axes**2/4)) @ rotation.T
    change = matrix @ cov+cov @ matrix.T
    second = cov+np.outer(center, center)
    second_dot = change+np.outer(center, drift)+np.outer(drift, center)
    upper = np.triu_indices(2)
    initial = area*np.r_[1., center, second[upper]]
    rate = initial*np.trace(matrix)+area*np.r_[0., drift, second_dot[upper]]
    within(raw[:2]-[initial, rate], 1e-8, 'ellipse raw moments')
    rows = widths(raw, FLOORS, False)
    within([rows[k].value-v for k, v in zip(('cx', 'cy', 'dcx', 'dcy'),
                                            [*center, *drift], strict=True)], 1e-8, 'centroid')
    expected = np.diag(rotation.T @ matrix @ rotation)*axes
    for j, name in enumerate(('major', 'minor')):
        within(rows[name].value-axes[j], 1e-8, 'ellipse axis')
        within(rows[name+'_speed'].value-expected[j], 1e-8, 'ellipse speed')
    within(rows['excess'].value, 1e-8, 'affine product')
    within(rows['angle'].value-angle, 1e-8, 'inclination')
    return dict(matrix=matrix.tolist(), expected=expected.tolist(),
                **{k: v.value for k, v in rows.items()})


def controls():
    axes = np.array([2.2, .9])
    tests = [affine(axes, m) for m in (np.zeros((2, 2)), np.array([[0., -3.], [3., 0.]]),
                                       np.array([[-2., .3], [.8, 1.]]))]
    near = principal(np.diag([1., 1.+1e-11]), np.array([[0., 3.], [3., 0.]]), 1e-9, 1e-8)
    require('angle' not in near and near['major_fraction'].error >= 1.5, 'near circle')
    disk = principal(np.eye(2), np.array([[0., 3.], [3., 0.]]), 1e-9, 1e-8, circle=True)
    within([disk['minor_speed'].value+3, disk['major_speed'].value-3], 1e-8, 'disk')
    gaussian = []
    field = DiffusingColumn()
    scale = GAMMA/(np.pi*A**2)
    for f in FRACTIONS:
        saved = contour_budget(field, field.origin, f, scale)
        verify(saved)
        row = measure(field, field.origin, f, scale, FINE, saved, fine=True)
        check(row.raw-row.independent, 'column independent')
        check(row.drift, 'column drift')
        radius = 1000*A*np.sqrt(-np.log1p(-f))
        for fixed in (False, True):
            result = widths(row.raw, FLOORS, fixed, circle=True)
            speed = 2*NU/A**2*radius if fixed else 0.
            for axis in ('major', 'minor'):
                within(result[axis].value-radius, 1e-6, 'Gaussian width')
                within(result[axis+'_speed'].value-speed, 1e-6, 'Gaussian speed')
            gaussian.append(dict(fraction=f, fixed=fixed, radius=radius, speed=speed,
                                 **{k: v.value for k, v in result.items()}))
    return dict(ellipse=tests, gaussian=gaussian, near_circle_bound=near['major_fraction'].error,
                disk=[disk[name+'_speed'].value for name in ('minor', 'major')], isolation=[])


def check(delta, name):
    within(delta/FLOORS, 1., name)
    return abs(delta)


def charges(rows):
    """Entrywise errors, preserving separate water and relative sensitivities."""
    main = rows['fine']
    archive_error = np.zeros_like(main.raw)
    archive_error[1, 0] = abs(main.checks['water_residual'])
    archive_error[2, 0] = abs(main.checks['fixed_residual'])+archive_error[1, 0]
    parts = dict(floor=FLOORS, independent=check(main.raw-main.independent, 'independent'),
                 archive=check(archive_error, 'archive'), drift=check(main.drift, 'drift'),
                 boundary=main.rim, level_rate=main.level_rate)
    for axis, (_, middle) in VARIATIONS.items():
        mid = rows[f'{axis}_{middle}']
        parts[axis] = (check(mid.raw-main.raw, axis)
                       + check(mid.independent-main.independent, 'independent '+axis))
    return dict(**parts, subtotal=sum(parts.values()))


def entries():
    for i, part in enumerate(PARTS):
        for j, term in enumerate(TERMS):
            yield (i, j), part, term


def summarize(groups, tag, log):
    peak, line = (groups[o]['fine'].raw for o in ('peak', 'line'))
    shift = check(peak-line, 'origin')
    costs = {k: charges(rows) for k, rows in groups.items()}
    total = np.maximum(*(p['subtotal'] for p in costs.values()))+shift
    for origin, parts in costs.items():
        for idx, part, term in entries():
            log.append(dict(**tag, origin=origin, part=part, moment=term,
                            **{k: v[idx] for k, v in parts.items()},
                            shift=shift[idx], total=total[idx]))
    return peak, total


def record(tag, result):
    row = dict(tag)
    for name, reading in result.items():
        row[name] = reading.value
        row['error_'+name] = reading.error
        row['sign_'+name] = resolved(reading.value, reading.error)
    return row


def run(folder):
    budgets, fixed, water, material, profiles = inputs()
    folder.mkdir()
    tests = controls()
    save_json(folder/'controls.json', tests)
    logs = {name: [] for name in ('moments', 'checks', 'uncertainty', 'rates')}
    alone = {}
    for gap in GAPS:
        mm = 1000*gap
        isolated = Section(gap, False)
        scale = isolated.vorticity(isolated.origin[None])[0, 1]
        for paired, case in enumerate(('isolated', 'pair')):
            for f in FRACTIONS:
                key = mm, case, f
                tag = dict(gap_mm=mm, case=case, fraction=f)
                groups = {}
                for origin in ('peak', 'line'):
                    rows = groups[origin] = {}
                    for label, orders in SETTINGS.items():
                        section = Section(gap, paired, orders.source)
                        center = section.peak() if origin == 'peak' else section.origin
                        row = measure(section, center, f, scale, orders,
                                      budgets[mm, paired, f, origin, label], label == 'fine',
                                      float(water[key]['error_level']),
                                      float(fixed[key]['error_level_rate_s2']),
                                      np.asarray(profiles[*key, origin]))
                        row.checks['water_residual'] = row.raw[1, 0]-material[*key, origin, label]
                        require(np.isfinite([row.raw, row.independent]).all(), 'nonfinite moments')
                        rows[label] = row
                        audit = dict(**tag, origin=origin, resolution=label)
                        logs['moments'].append(dict(**audit, **{
                            prefix+part+'_'+term: method[idx]
                            for prefix, method in (('', row.raw), ('alt_', row.independent))
                            for idx, part, term in entries()}))
                        if label == 'fine':
                            logs['checks'].append(dict(**audit, **row.checks))
                raw, errors = summarize(groups, tag, logs['uncertainty'])
                if not paired:
                    if gap == GAPS[1]:
                        delta = check(raw-alone[f], 'isolation')
                        tests['isolation'].append(dict(fraction=f, changes=delta.tolist()))
                    alone[f] = raw
                for region in ('marked', 'fixed'):
                    result = widths(raw, errors, region == 'fixed')
                    require('angle' in result, 'unresolved physical axes')
                    logs['rates'].append(record(dict(**tag, region=region), result))
                    if paired:
                        original = alone[f, region]
                        diff = {k: v-original[k] for k, v in result.items()}
                        require(abs(diff['angle'].value) < np.pi/2, 'axis wrap')
                        logs['rates'].append(record(dict(gap_mm=mm, case='difference',
                                                        fraction=f, region=region), diff))
                    else:
                        alone[f, region] = result
                save_json(folder/'controls.json', tests)
                for name, data in logs.items():
                    write_csv(folder/(name+'.csv'), data)
                print(mm, case, f, 'checked', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
