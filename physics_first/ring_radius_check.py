"""Reproduce R338 controls and save initial signed radii, fluxes and rates."""
import argparse
import csv
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import axis_ring, ring_strain as rs
from .ring_radius import (A, GAMMA, NU, FRACTIONS, GAPS, NORMAL, Resolution,
                          Section, budget, crossing, require, within)
from .ring_thresholds import write_csv

EVIDENCE = Path('docs/physics-first')
FINE = Resolution()
VARIATIONS = dict(source=(128, 256), radial=(8, 12), angular=(24, 48), divisor=(32, 64))
CENTERS = ('line', 'peak')
FLOOR = 1e-6  # mm/s


def read(path):
    with (EVIDENCE / path).open() as handle:
        return list(csv.DictReader(handle))


def verify_inputs():
    for line in (EVIDENCE/'r338/inputs.sha256').read_text().splitlines():
        digest, filename = line.split()
        require(sha256(Path(filename).read_bytes()).hexdigest() == digest, filename)


def local_rates(section, points, divisor):
    """Projected vorticity budget with independent velocity and Bessel differences."""
    _, jac, omega, lap, _ = section.state(points)
    w = omega[:, 1]
    exact = jac[:, 1, 1] + NU*lap[:, 1]/w
    h = A/divisor
    velocity = section.velocity
    stretch = (velocity(points+h*NORMAL) - velocity(points-h*NORMAL))[:, 1]/(2*h)
    center = section.vorticity(points)[:, 1]
    second = sum(section.vorticity(points + h*e)[:, 1] - 2*center
                 + section.vorticity(points - h*e)[:, 1] for e in rs.AXES)
    return exact, stretch + NU*second/(h**2*center)


def release_checks():
    verify_inputs()
    saved = read('ring-experiment/sensitivity.csv')
    assignment = read('r291/assignment.csv')
    checks = {}
    for gap in GAPS:
        pair = Section(gap, True)
        iso = Section(gap, False)
        target, = [v for v in saved if float(v['gap']) == gap and v['varied'] in ('nominal','gap')]
        peak = pair.peak()
        offsets = pair.basis @ (peak - pair.origin)/A
        saved_peak = np.array([float(target[k]) for k in ('peak_radial_a', 'peak_second_a')])
        within(offsets - saved_peak, 1e-6, 'peak location')
        shoulders = pair.origin + A*np.array([-.75, -.5, .5, .75])[:, None]*pair.basis[0]
        points = np.vstack([pair.origin, peak, shoulders])
        names = ['line_net', 'peak_net', 'in75_net', 'in50_net', 'out50_net', 'out75_net']
        expected = np.array([float(target[k]) for k in names])
        result = dict(peak_offset_a=offsets.tolist(), fd_errors={})
        for label, section in [('isolated', iso), ('pair', pair)]:
            probes = points if section.paired else np.vstack((iso.origin, iso.peak(), shoulders))
            errors = []
            for d in (32, 64, 128):
                exact, differenced = local_rates(section, probes, d)
                errors.append(within(exact - differenced, rs.TOL, 'local vorticity rate'))
            result['fd_errors'][label] = errors
            result[label] = dict(zip(names, exact))
        result['profile_max_s'] = within(exact - expected, 1e-6, 'saved local rates')
        if gap == .008:
            errors = []
            for row in assignment:
                if float(row['gap_mm']) == 8 and float(row['radius_mm']) == 4:
                    for f in FRACTIONS:
                        r = crossing(pair, pair.origin, f, FINE)
                        errors.append(1000*r - float(row[f'r{int(100*f)}_inside_midplane_mm']))
            require(len(errors) == 6, 'missing archive rows')
            result['crossing_error_mm'] = within(errors, 1e-8, 'assigned radii')
        checks[str(int(gap*1000))] = result
    return checks


class DiffusingColumn:
    """Unbounded straight Gaussian with azimuthal velocity and no stretching."""
    basis = rs.AXES[[0, 2]] * np.array([[1.], [-1.]])
    paired = False
    gap = .008
    origin = np.zeros(3)

    def vorticity(self, p):
        z = (p[:, 0]**2 + p[:, 2]**2)/A**2
        return (GAMMA/(np.pi*A**2)*np.exp(-z))[:, None]*NORMAL

    def velocity(self, p):
        r2 = p[:, 0]**2 + p[:, 2]**2
        scale = np.divide(-np.expm1(-r2/A**2), r2, out=np.full_like(r2, 1/A**2), where=r2 > 0)
        return (GAMMA/(2*np.pi)*scale)[:, None]*np.cross(NORMAL, p)

    def state(self, p):
        u, w = self.velocity(p), self.vorticity(p)
        r2 = rs.dot(p, p)
        lap = (4*(r2/A**2 - 1)/A**2)[:, None]*w
        grad = -2*p*w[:, 1:2]/A**2
        rotation = np.cross(NORMAL, rs.AXES).T
        factor = -GAMMA*np.expm1(-r2/A**2)/(2*np.pi*r2)
        jac = factor[:, None, None]*rotation
        jac += ((w[:, 1]-2*factor)/r2)[:, None, None]*np.cross(NORMAL, p)[:, :, None]*p[:, None, :]
        return u, jac, w, lap, grad


def verify_budget(row):
    r = row['radius_m']
    within(np.array([row['flux'], row['loop']])/GAMMA - row['fraction'], 1e-9, 'flux')
    within((row['loop'] - row['flux'])/GAMMA, 1e-9, 'Stokes')
    within((row['line_slope'] - row['slope'])*A/GAMMA, 1e-9, 'radial slope')
    within(row['drift_mm_s'], 1e-9, 'rigid drift')
    for part in ('transport', 'diffusion'):
        within(1000*(row[part]/row['slope'] - row['loop_'+part]/row['line_slope']),
               FLOOR, 'moving rim '+part)
    within(row['speed_mm_s'] - row['rim_mm_s'], FLOOR, 'moving rim total')
    require(0 < r and np.isfinite(list(row.values())).all(), 'nonfinite budget')


def column_checks():
    control = DiffusingColumn()
    results = []
    for f in FRACTIONS:
        row = budget(control, control.origin, f)
        verify_budget(row)
        within(row['radius_m']/A - np.sqrt(-np.log1p(-f)), 1e-10, 'Gaussian radius')
        within(row['fractional_s'] - 2*NU/A**2, 1e-8, 'Gaussian speed')
        within(row['rim_mm_s']/(1000*row['radius_m']) - 2*NU/A**2, 1e-6, 'Gaussian rim')
        results.append(row)
    return results


def controls():
    return dict(release=release_checks(), gaussian=column_checks())


def archive_check(row):
    """Only the geometric-line marker is available across the R291 history."""
    name = f"r{int(100*row['fraction'])}_m"
    series = [s for s in read('r291/sections/n16_L80_s4.csv')
              if s['definition'] == 'marker' and s['metric'] == name]
    t = np.array([float(s['time_s']) for s in series])
    within(t - np.arange(41)*.0005, 1e-14, 'archive cadence')
    y = 1000*np.array([float(s['value_SI']) for s in series])
    expected = -1000*(row['transport']+row['diffusion']*axis_ring.NU/NU)/row['slope']
    result = dict(fraction=row['fraction'], release_delta_mm=1000*row['radius_m'] - y[0],
                  archive_nu_speed=expected, estimates=[])
    for stride in (4, 2, 1):
        h = t[stride]
        d1, d2, d3 = (y[stride:4*stride:stride]-y[0])/h
        result['estimates'].append(dict(h_s=h, linear=d1, quadratic=2*d1-d2/2,
                                        cubic=3*d1-1.5*d2+d3/3))
    result['relative_error'] = within(result['estimates'][-1]['cubic']/expected-1,
                                      .02, 'isolated history')
    return result


def numerical_errors(rows):
    main = rows['fine']
    errors = {}
    scale = 1000*main['radius_m']
    split = sum(1000*abs(main[part]/main['slope'] - main['loop_'+part]/main['line_slope'])
                for part in ('transport', 'diffusion'))
    for key, factor in [('speed_mm_s', 1.), ('fractional_s', scale)]:
        error = (FLOOR + split + main['drift_mm_s']) / factor
        for axis, (_, middle) in VARIATIONS.items():
            other = rows[f'{axis}_{middle}']
            if axis == 'divisor':
                change = (main['rim_mm_s'] - other['rim_mm_s']) / factor
            else:
                change = main[key] - other[key]
            within(factor*change, 1e-5, 'last refinement '+axis)
            error += abs(change)
        errors[key] = error
    return errors


def measure(gap, paired, center_kind, fraction):
    levels = [('fine', FINE)] + [(f'{axis}_{v}', replace(FINE, **{axis: v}))
                                 for axis, variations in VARIATIONS.items() for v in variations]
    rows = {}
    for label, res in levels:
        section = Section(gap, paired, res.source)
        center = section.origin if center_kind == 'line' else section.peak()
        row = budget(section, center, fraction, res)
        require(row is not None, f'missing or ill-conditioned crossing {gap, paired, center_kind, fraction, label}')
        if label == 'fine':
            verify_budget(row)
        rows[label] = dict(gap_mm=1000*gap, paired=int(paired), center=center_kind,
                           level=label, x_m=center[0], z_m=center[2], **row)
    return rows, numerical_errors(rows)


def classify(value, error):
    if error >= abs(value)/4:
        return 'unresolved'
    return 'positive' if value > 0 else 'negative'


def comparisons(data):
    for gap in GAPS:
        for f in FRACTIONS:
            for case in ('isolated', 'pair', 'difference'):
                for quantity in ('speed_mm_s', 'fractional_s'):
                    values, uncertainties = {}, []
                    for center in CENTERS:
                        single, es = data[gap, False, center, f]
                        pair, ep = data[gap, True, center, f]
                        s, p = single[quantity], pair[quantity]
                        if case == 'difference':
                            value, bound = p-s, ep[quantity]+es[quantity]
                        elif case == 'isolated':
                            value, bound = s, es[quantity]
                        else:
                            value, bound = p, ep[quantity]
                        values[center] = value
                        uncertainties.append(bound)
                    shift = abs(values['line']-values['peak'])
                    total = max(uncertainties)+shift
                    yield dict(gap_mm=1000*gap, fraction=f, case=case, quantity=quantity,
                               **values, numerical=max(uncertainties), center_shift=shift,
                               combined=total, line_sign=classify(values['line'], total),
                               peak_sign=classify(values['peak'], total))


def save_json(path, data):
    path.write_text(json.dumps(data, allow_nan=False, indent=2)+'\n')


def run(folder):
    folder.mkdir()
    checks = controls()
    checks.update(history=[], isolated_position_errors_mm_s=[])
    save_json(folder/'controls.json', checks)
    data, profiles = {}, []
    for paired in (False, True):
        for gap in GAPS:
            for center in CENTERS:
                for f in FRACTIONS:
                    rows, errors = measure(gap, paired, center, f)
                    row = rows['fine']
                    data[gap, paired, center, f] = row, errors
                    profiles.extend(rows.values())
                    write_csv(folder/'budgets.csv', profiles)
                    if not paired and gap == GAPS[0] and center == 'line':
                        checks['history'].append(archive_check(row))
                    if not paired and gap == GAPS[1]:
                        first = data[GAPS[0], False, center, f][0]
                        shift = within(row['speed_mm_s']-first['speed_mm_s'], 1e-9, 'position')
                        checks['isolated_position_errors_mm_s'].append(shift)
                    print(row['gap_mm'], 'pair' if paired else 'alone', center, f,
                          row['speed_mm_s'], row['fractional_s'], flush=True)
        save_json(folder/'controls.json', checks)
    write_csv(folder/'comparison.csv', list(comparisons(data)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
