"""Measure the R344 facing-plane rates using matched R339 release budgets."""
import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_contour import measure
from .ring_contour_check import FINE, VARIATIONS, resolved, verify
from .ring_exchange import FLOOR, ROOT, SPEED, TAU, FourierRim, cubic_split, rim_rates, root_shift
from .ring_radius import A, FRACTIONS, GAMMA, GAPS, NU, Section, require, within
from .ring_radius_check import EVIDENCE, DiffusingColumn, read, save_json
from .ring_thresholds import write_csv

RATES = ('entry', 'exit', 'water')
SETTINGS = {'fine': FINE, **{f'{key}_{v}': replace(FINE, **{key: v})
                             for key, values in VARIATIONS.items() for v in values}}


def inputs():
    for line in (EVIDENCE/'r344/inputs.sha256').read_text().splitlines():
        digest, path = line.split()
        require(sha256(Path(path).read_bytes()).hexdigest() == digest, path)
    budgets = {}
    for row in read('r339/budgets.csv'):
        key = (float(row.pop('gap_mm')), int(row.pop('paired')), float(row.pop('fraction')),
               row.pop('origin'), row.pop('resolution'))
        budget = {k: float(v) for k, v in row.items()}
        require(np.isfinite(list(budget.values())).all(), 'nonfinite budget')
        if key[-1] == 'fine':
            verify(dict(fraction=key[2], **budget))
        budgets[key] = budget
    comparison = {(float(r['gap_mm']), r['case'], float(r['fraction'])): r
                  for r in read('r339/comparison.csv')}
    require(len(budgets) == 264 and len(comparison) == 18, 'missing R339 records')
    return budgets, comparison


def controls():
    """Known one-way diffusion, rigid shifts and opposing arcs with a small net."""
    gaussian = []
    column = DiffusingColumn()
    scale = GAMMA/(np.pi*A**2)
    for f in FRACTIONS:
        saved = measure(column, column.origin, f, scale)
        verify(saved)
        row, profile, *_ = rim_rates(column, column.origin, f, scale, FINE, saved, True)
        exact = -4e6*np.pi*NU*np.log1p(-f)
        speed = 2000*NU/A*np.sqrt(-np.log1p(-f))
        for key in ('relative_mm_s', 'alt_mm_s'):
            within(profile[key]-speed, SPEED, 'Gaussian speed')
        for prefix in ('', 'alt_'):
            within(row[prefix+'entry']-exact, FLOOR, 'Gaussian entry')
            within(row[prefix+'exit'], FLOOR, 'Gaussian exit')
            within(row[prefix+'water'], FLOOR, 'Gaussian water')
        gaussian.append(dict(fraction=f, exact_entry=exact, exact_speed=speed, **row))
    waves = []
    t = TAU*np.arange(128)/128
    for bias, phase in ((0., 0.), (.0001, .17), (-.2, .4)):
        # q = 3 (sin(2θ+φ) + b). Integrate over the positive lobe analytically.
        samples = 3*(np.sin(2*t+phase)+bias)
        entry = 3*(2*np.sqrt(1-bias**2)+bias*(np.pi+2*np.arcsin(bias)))
        exit_rate = entry - 3*TAU*bias
        a, b = FourierRim(samples).split(), cubic_split(samples)
        require(len(a.roots) == 4, 'wave count')
        shift = within(root_shift(a, b), ROOT, 'wave zeros')
        for split in (a, b):
            within(split.entry-entry, FLOOR, 'wave entry')
            within(split.exit-exit_rate, FLOOR, 'wave exit')
        waves.append(dict(bias=bias, phase=phase, exact_entry=entry, exact_exit=exit_rate,
                          entry=a.entry, exit=a.exit, alt_entry=b.entry, alt_exit=b.exit,
                          roots=a.roots.tolist(), root_shift=shift))
    for sign in (-1, 1):
        for split in (FourierRim(sign*np.ones_like(t)).split(), cubic_split(sign*np.ones_like(t))):
            within(split.entry-max(sign, 0)*TAU, FLOOR, 'one-way entry')
            within(split.exit-max(-sign, 0)*TAU, FLOOR, 'one-way exit')
    for samples in (1-np.cos(t), np.cos(t)-np.cos(.002)):
        try:
            FourierRim(samples).split()
        except ValueError:
            continue
        raise ValueError('unresolved contact accepted')
    return dict(gaussian=gaussian, waves=waves, one_way=True, refused_contacts=2,
                isolated_position_errors=[])


def envelope(rows, key, level_error):
    """Absolute sensitivities in mm²/s. Keep opposite errors separate."""
    main = rows['fine']
    items = dict(floor=FLOOR, independent=abs(main[key]-main['alt_'+key]),
                 drift=main['drift_'+key], zeros=main.get('zero_'+key, 0.),
                 level=level_error*main['coarea'] if key != 'water' else 0.,
                 strain=abs(main['water']-main['strain_water']) if key == 'water' else 0.,
                 flow=abs(main['water']-main['flow_water']) if key == 'water' else 0.)
    for axis, (_, mid) in VARIATIONS.items():
        field = ('alt_' if axis == 'divisor' else '')+key
        items[axis] = within(rows[f'{axis}_{mid}'][field]-main[field], FLOOR, 'last '+axis)
    return dict(**items, subtotal=sum(items.values()))


def summarize(groups, reference, identity, errors):
    main, other = (groups[o]['fine'] for o in ('peak', 'line'))
    result = {}
    require(main['count'] == other['count'], 'origin crossing count')
    for key in RATES:
        shift = within(main[key]-other[key], FLOOR, 'origin '+key)
        panels = {origin: envelope(rows, key, float(reference['error_level_rate_s2']))
                  for origin, rows in groups.items()}
        result[key] = main[key]
        result['error_'+key] = shift + max(p['subtotal'] for p in panels.values())
        for origin, panel in panels.items():
            errors.append(dict(**identity, rate=key, origin=origin, **panel,
                               shift=shift, total=result['error_'+key]))
    return result


def decide(row, reference):
    row['net'] = row['entry']-row['exit']
    row['error_net'] = row['error_entry']+row['error_exit']
    row['fixed'] = row['net']+row['water']
    row['error_fixed'] = row['error_net']+row['error_water']
    row['r339'] = float(reference['area_rate_mm2_s'])
    row['residual'] = row['fixed']-row['r339']
    row['error_residual'] = row['error_fixed']+float(reference['error_area_rate_mm2_s'])
    within(row['residual'], FLOOR, 'R339 comparison')
    for key in (*RATES, 'net', 'fixed', 'residual'):
        row['sign_'+key] = resolved(row[key], row['error_'+key])
    return row


def run(folder: Path):
    budgets, refs = inputs()
    folder.mkdir()
    checks = controls()
    save_json(folder/'controls.json', checks)
    cases = {}
    logs = {k: [] for k in ('rates', 'profiles', 'crossings', 'zeros', 'changes',
                             'checks', 'uncertainty')}
    for gap in GAPS:
        mm = 1000*gap
        isolated = Section(gap, False)
        scale = isolated.vorticity(isolated.origin[None])[0, 1]
        for paired, case in enumerate(('isolated', 'pair')):
            for f in FRACTIONS:
                identity = dict(gap_mm=mm, case=case, fraction=f)
                groups = {}
                for origin in ('peak', 'line'):
                    tag = dict(**identity, origin=origin)
                    rows = groups[origin] = {}
                    for label, orders in SETTINGS.items():
                        section = Section(gap, paired, orders.source)
                        center = section.peak() if origin == 'peak' else section.origin
                        saved = budgets[mm, paired, f, origin, label]
                        args = (section, center, f, scale, orders, saved)
                        if label == 'fine':
                            row, profile, primary, second, zeros = rim_rates(*args, fine=True)
                            logs['profiles'].extend(dict(**tag, **dict(zip(profile, values)))
                                                    for values in zip(*profile.values(), strict=True))
                            logs['checks'].append(dict(**tag, **row))
                            logs['zeros'].extend(dict(**tag, **item) for item in zeros)
                            for method, split in [('Fourier', primary), ('cubic', second)]:
                                for angle, slope in zip(split.roots, split.slopes, strict=True):
                                    logs['crossings'].append(dict(**tag, method=method,
                                                                  angle_rad=angle, slope=slope))
                        else:
                            row = rim_rates(*args)
                        require(np.isfinite(list(row.values())).all(), 'nonfinite measurement')
                        require(row['count'] == primary.roots.size, 'refinement crossing count')
                        rows[label] = row
                        logs['changes'].append(dict(**tag, resolution=label,
                            **{key: row[key] for key in ('entry', 'exit', 'water', 'alt_entry',
                               'alt_exit', 'alt_water', 'count', 'speed_error', 'root_error',
                               'level_s', 'level_rate_s2')}))
                ref = refs[mm, case, f]
                result = summarize(groups, ref, identity, logs['uncertainty'])
                cases[mm, case, f] = result
                logs['rates'].append(decide(dict(**identity, **result), ref))
                if not paired and gap == GAPS[1]:
                    prior = cases[1000*GAPS[0], case, f]
                    differences = {k: within(result[k]-prior[k], FLOOR, 'isolated '+k)
                                   for k in RATES}
                    checks['isolated_position_errors'].append(dict(fraction=f, **differences))
                if paired:
                    single = cases[mm, 'isolated', f]
                    delta = {k: v + (single[k] if k.startswith('error_') else -single[k])
                             for k, v in result.items()}
                    logs['rates'].append(decide(dict(gap_mm=mm, case='difference', fraction=f,
                                                     **delta), refs[mm, 'difference', f]))
                print(mm, case, f, result, flush=True)
                save_json(folder/'controls.json', checks)
                for name, data in logs.items():
                    if data:
                        write_csv(folder/(name+'.csv'), data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
