"""Run the R339 instantaneous contour checks and preserve signed comparisons."""
import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_contour import Orders, measure
from .ring_radius import A, FRACTIONS, GAMMA, GAPS, NU, Section, require, within
from .ring_radius_check import DiffusingColumn, EVIDENCE, read, save_json
from .ring_thresholds import write_csv

FINE = Orders()
VARIATIONS = dict(source=(128, 256), radial=(8, 12), angular=(32, 64),
                  digits=(5, 9), divisor=(32, 64))
FLOORS = dict(area_rate_mm2_s=2e-5, speed_mm_s=2e-6, level_rate_s2=1e-3)


def check_inputs():
    for line in (EVIDENCE/'r339/inputs.sha256').read_text().splitlines():
        expected, name = line.split()
        require(sha256(Path(name).read_bytes()).hexdigest() == expected, name)


def discrepancies(row):
    """Charge split errors independently, including the loop shape variation."""
    flow = row['stretch'] + row['advection']
    split = abs(flow - row['loop_flow']) + abs(row['diffusion'] - row['loop_diffusion'])
    fixed = row['loop_flow'] + row['loop_diffusion']
    shape = abs(row['loop_area_rate_mm2_s'] + 1e6*fixed/row['level_s'])
    area = 1e6*split/row['level_s'] + shape
    return dict(area_rate_mm2_s=area, speed_mm_s=area/(2*np.pi*row['radius_mm']),
                level_rate_s2=abs(row['level_rate_s2'] - row['loop_level_rate_s2']))


def verify(row):
    f = row['fraction']
    within(np.array([row['flux'], row['loop']])/GAMMA - f, 1e-9, 'target')
    within((row['flux']-row['loop'])/GAMMA, 1e-9, 'Stokes')
    within(row['area_mm2']-row['loop_area_mm2'], 1e-9, 'loop area')
    within(row['rim_error'], 1e-10, 'rim')
    within(row['slope_relative'], 1e-8, 'flux sensitivity')
    within(row['edge_error_s'], .02, 'edge rate')
    within(row['drift_mm2_s'], 1e-8, 'drift area')
    within(row['level_drift_s2'], 1e-6, 'drift level')
    for key, error in discrepancies(row).items():
        within(error, FLOORS[key], 'split '+key)
        within(row[key]-row['loop_'+key], FLOORS[key], 'loop '+key)


def gaussian():
    rows = []
    section = DiffusingColumn()
    scale = GAMMA/(np.pi*A**2)
    for f in FRACTIONS:
        row = measure(section, section.origin, f, scale)
        verify(row)
        radius = 1000*A*np.sqrt(-np.log1p(-f))
        level = scale*(1-f)
        within(row['level_s']-level, 1e-9, 'Gaussian level')
        within(row['radius_mm']-radius, 1e-9, 'Gaussian radius')
        rate = 2*NU/A**2
        expected = dict(area_rate_mm2_s=2*rate*np.pi*radius**2,
                        speed_mm_s=rate*radius, level_rate_s2=-2*rate*level)
        for key, value in expected.items():
            for prefix in ('', 'loop_'):
                within(row[prefix+key]-value, FLOORS[key], 'Gaussian '+prefix+key)
        rows.append(row)
    return rows


def envelope(rows):
    main = rows['fine']
    drift = dict(area_rate_mm2_s=main['drift_mm2_s'],
                 speed_mm_s=main['drift_mm2_s']/(2*np.pi*main['radius_mm']),
                 level_rate_s2=main['level_drift_s2'])
    errors = {}
    for key, discrepancy in discrepancies(main).items():
        error = FLOORS[key] + drift[key] + discrepancy
        for axis, (_, mid) in VARIATIONS.items():
            name = 'loop_'+key if axis == 'divisor' else key
            change = main[name] - rows[f'{axis}_{mid}'][name]
            error += within(change, FLOORS[key], 'last '+axis+' '+key)
        errors[key] = error
    return errors


def resolved(value, error):
    require(np.isfinite([value, error]).all() and error >= 0, 'invalid uncertainty')
    if error >= abs(value)/4:
        return 'unresolved'
    return 'positive' if value > 0 else 'negative'


def summarize(rows):
    fine, other = rows['peak']['fine'], rows['line']['fine']
    bounds = [envelope(group) for group in rows.values()]
    result = {key: fine[key] for key in ('area_mm2', 'radius_mm', 'level_s')}
    for key, floor in FLOORS.items():
        shift = within(fine[key]-other[key], floor, 'origin '+key)
        result[key] = fine[key]
        result['error_'+key] = shift + max(e[key] for e in bounds)
    return result


def compare(data, markers):
    for gap in GAPS:
        for f in FRACTIONS:
            single = data[gap, False, f]
            pair = data[gap, True, f]
            difference = {key: pair[key] + (value if key.startswith('error_') else -value)
                          for key, value in single.items()}
            for case, values in [('isolated', single), ('pair', pair), ('difference', difference)]:
                row = dict(gap_mm=gap*1000, fraction=f, case=case, **values)
                for key in FLOORS:
                    row['sign_'+key] = resolved(values[key], values['error_'+key])
                marker = markers[1000*gap, f, case]
                for name in ('line', 'peak'):
                    speed = float(marker[name])
                    delta = values['speed_mm_s'] - speed
                    error = values['error_speed_mm_s'] + float(marker['numerical'])
                    row[name+'_mm_s'] = speed
                    row['minus_'+name+'_mm_s'] = delta
                    row['sign_minus_'+name] = resolved(delta, error)
                row['marker_difference_error_mm_s'] = error
                row['r338_combined_mm_s'] = float(marker['combined'])
                yield row


def run(folder: Path):
    check_inputs()
    folder.mkdir()
    checks = dict(gaussian=gaussian(), isolated_position_errors=[])
    save_json(folder/'controls.json', checks)
    markers = {(float(r['gap_mm']), float(r['fraction']), r['case']): r
               for r in read('r338/comparison.csv') if r['quantity'] == 'speed_mm_s'}
    require(len(markers) == 18, 'incomplete marker data')
    data, profiles = {}, []
    settings = [('fine', FINE)] + [(f'{key}_{v}', replace(FINE, **{key: v}))
                                   for key, values in VARIATIONS.items() for v in values]
    for gap in GAPS:
        isolated = Section(gap, False)
        scale = isolated.vorticity(isolated.origin[None])[0, 1]
        for paired in (False, True):
            for f in FRACTIONS:
                groups = {}
                for origin in ('peak', 'line'):
                    rows = {}
                    for label, orders in settings:
                        section = Section(gap, paired, orders.source)
                        center = section.peak() if origin == 'peak' else section.origin
                        row = measure(section, center, f, scale, orders)
                        require(np.isfinite(list(row.values())).all(), 'nonfinite reading')
                        profiles.append(dict(gap_mm=1000*gap, paired=int(paired), origin=origin,
                                             resolution=label, **row))
                        if label == 'fine':
                            write_csv(folder/'budgets.csv', profiles)
                            verify(row)
                        rows[label] = row
                    groups[origin] = rows
                write_csv(folder/'budgets.csv', profiles)
                result = summarize(groups)
                if not paired and gap == GAPS[1]:
                    other = data[GAPS[0], False, f]
                    errors = {k: within(result[k]-other[k], floor, 'isolated '+k)
                              for k, floor in FLOORS.items()}
                    checks['isolated_position_errors'].append(dict(fraction=f, **errors))
                    save_json(folder/'controls.json', checks)
                data[gap, paired, f] = result
                print(1000*gap, 'pair' if paired else 'isolated', f, result, flush=True)
    write_csv(folder/'comparison.csv', list(compare(data, markers)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
