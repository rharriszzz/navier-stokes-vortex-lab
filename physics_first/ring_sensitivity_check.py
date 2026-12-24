"""Check and archive the R349 release comparisons. Run from the repository root."""
import argparse
from dataclasses import asdict, replace
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_contour_check import (FINE, FLOORS, VARIATIONS, discrepancies, resolved,
                                 verify)
from .ring_radius import A, FRACTIONS, GAMMA, NORMAL, NU, require, within
from .ring_radius_check import DiffusingColumn, EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection, Release, measurements
from .ring_strain import AXES, RADIUS
from .ring_thresholds import write_csv

SPLIT = ('flow_mm2_s', 'viscous_mm2_s')
LIMITS = dict(FLOORS, **dict.fromkeys(SPLIT, FLOORS['area_rate_mm2_s']))
LABELS = ('nominal', 'gamma_low', 'gamma_high', 'core_low', 'core_high',
          'gap_low', 'gap_high', 'tilt_low', 'tilt_high')
OFFSETS = (32, 64, 128)


def inputs():
    lines = (EVIDENCE/'r349/inputs.sha256').read_text().splitlines()
    require(len(lines) == 21, "incomplete input manifest")
    for line in lines:
        expected, name = line.split()
        require(sha256(Path(name).read_bytes()).hexdigest() == expected, name)
    require(RADIUS == .015 and NU == 1.0034e-6, 'release constants')
    rows = read('ring-experiment/sensitivity.csv')
    cases = {}
    for label, row in zip(LABELS, rows, strict=True):
        require(label.split('_')[0] == row['varied'], 'preparation order')
        case = Release(*(float(row[k]) for k in ('gap', 'core', 'gamma', 'tilt')))
        if cases:
            base = asdict(cases['nominal'][0])
            changed = [k for k, v in asdict(case).items() if v != base[k]]
            require(changed == [row['varied']], 'expected one change')
            k = changed[0]
            require((getattr(case, k) < base[k]) == label.endswith('low'), 'direction')
        cases[label] = case, row
    return cases


def verify_budget(row, gamma):
    # Only the two circulation checks in R339 refer to the original Γ.
    scale = GAMMA/gamma
    verify(dict(row, flux=row['flux']*scale, loop=row['loop']*scale))
    require(row['low_residual'] > 0 > row['high_residual'], 'flux bracket')
    within(row['area_rate_mm2_s'] - sum(row[k] for k in SPLIT), 1e-11, 'split closure')


class Column(DiffusingColumn):
    """Change length and strength in the exact straight-column control."""
    def __init__(self, case):
        self.release = case
        self.length = case.core/A
        self.strength = case.gamma/GAMMA
        self.reference = DiffusingColumn()

    def vorticity(self, p):
        return self.reference.vorticity(p/self.length)*(self.strength/self.length**2)

    def velocity(self, p):
        return self.reference.velocity(p/self.length)*(self.strength/self.length)

    def state(self, p):
        fields = self.reference.state(p/self.length)
        return tuple(x*(self.strength/self.length**power)
                     for x, power in zip(fields, (1, 2, 2, 4, 3), strict=True))


def gaussian(case):
    column = Column(case)
    scale = case.gamma/(np.pi*case.core**2)
    for f in FRACTIONS:
        row, = measurements(column, column.origin, f, scale)
        verify_budget(row, case.gamma)
        radius = 1000*case.core*np.sqrt(-np.log1p(-f))
        level = scale*(1-f)
        rate = 2*NU/case.core**2
        within(row['level_s']-level, 1e-9, 'Gaussian level')
        within(row['radius_mm']-radius, 1e-9, 'Gaussian radius')
        expected = dict(area_rate_mm2_s=2*rate*np.pi*radius**2, speed_mm_s=rate*radius,
                        level_rate_s2=-2*rate*level, flow_mm2_s=0.,
                        viscous_mm2_s=2*rate*np.pi*radius**2)
        for key, value in expected.items():
            for prefix in ('', 'loop_'):
                within(row[prefix+key]-value, LIMITS[key], 'Gaussian '+prefix+key)
        yield dict(core=case.core, gamma=case.gamma, **row)


def local_rates(section):
    a = section.release.core
    shoulders = section.origin + a*np.array([-.75, -.5, .5, .75])[:, None]*section.basis[0]
    points = np.vstack((section.origin, section.peak, shoulders))
    _, jac, omega, lap, _ = section.state(points)
    return jac[:, 1, 1] + NU*lap[:, 1]/omega[:, 1]


def peak_check(sections, archived):
    section = sections[FINE.source]
    case = section.release
    peak = section.peak[None]
    xy = section.basis @ (section.peak - section.origin)/case.core
    rates = {n: local_rates(s) for n, s in sections.items()}
    fine = rates[FINE.source]
    error = 1e-6 + within(fine[1]-rates[256][1], 1e-6, 'peak source refinement')
    saved = None
    if section.paired:
        saved = float(archived['peak_net'])
        keys = ('line_net', 'peak_net', 'in75_net', 'in50_net', 'out50_net', 'out75_net')
        within(xy - [float(archived[k]) for k in ('peak_radial_a', 'peak_second_a')],
               1e-6, 'peak position')
        within(fine - [float(archived[k]) for k in keys], 1e-6, 'archived rates')
        error += abs(fine[1]-saved)
    # Independent second-order differences of the material rate at the peak.
    fd = []
    w = section.vorticity(peak)[0, 1]
    for divisor in OFFSETS:
        h = case.core/divisor
        strain = (section.velocity(peak+h*NORMAL)-section.velocity(peak-h*NORMAL))[0, 1]/(2*h)
        second = (section.vorticity(peak+h*AXES) + section.vorticity(peak-h*AXES))[:, 1] - 2*w
        fd.append(strain+NU*second.sum()/(h*h*w))
        within(fd[-1]-fine[1], .02, 'peak derivatives')
    error += abs(fd[-1]-fine[1]) + abs(fd[-1]-fd[-2])
    sign = resolved(fine[1], error)
    if saved is not None:
        require(sign == resolved(saved, error), 'peak classification')
    return dict(offset_a=xy.tolist(), rates_s=fine.tolist(), saved_peak_s=saved,
                source_peak_s=[rates[n][1] for n in sorted(rates)], fd_peak_s=fd,
                error_s=error, sign=sign)


def uncertainty(rows):
    """Charge the R339 floors and corrections separately for each reported rate."""
    main = rows['fine']
    drift = dict.fromkeys(LIMITS, main['drift_mm2_s'])
    drift['speed_mm_s'] /= 2*np.pi*main['radius_mm']
    drift['level_rate_s2'] = main['level_drift_s2']
    split = discrepancies(main)
    for key in SPLIT:
        split[key] = abs(main[key]-main['loop_'+key])
    parts = dict(floor=LIMITS, drift=drift, independent=split)
    for axis, (_, mid) in VARIATIONS.items():
        other = rows[f'{axis}_{mid}']
        parts[axis] = {}
        for key, limit in LIMITS.items():
            name = 'loop_'+key if axis == 'divisor' else key
            parts[axis][key] = within(main[name]-other[name], limit, 'last '+axis+' '+key)
    return parts


def summarize(groups):
    errors = {origin: uncertainty(rows) for origin, rows in groups.items()}
    main, other = (groups[o]['fine'] for o in ('peak', 'line'))
    shift = {k: within(main[k]-other[k], limit, 'origin '+k) for k, limit in LIMITS.items()}
    result = {}
    for key in LIMITS:
        result[key] = main[key]
        result['error_'+key] = shift[key] + max(sum(part[key] for part in parts.values())
                                                for parts in errors.values())
    errors['both'] = dict(origin_shift=shift)
    return result, errors


def reference(row, baseline):
    """Compare time-zero rates under translation/rotation or to R339."""
    limits = dict(LIMITS, area_mm2=1e-9, level_s=1e-8)
    return {k: within(row[k]-baseline[k], limit, 'reference '+k) for k, limit in limits.items()}


def scaling(row, base, k):
    """At fixed geometry, the shape is invariant, flow scales with Γ, diffusion cancels Γ."""
    flow = k*base['flow_mm2_s']
    viscous = base['viscous_mm2_s']
    expected = dict(area_mm2=base['area_mm2'], level_s=k*base['level_s'],
                    flow_mm2_s=flow, viscous_mm2_s=viscous, area_rate_mm2_s=flow+viscous)
    limits = dict(LIMITS, area_mm2=1e-9, level_s=1e-8)
    return {name: within(row[name]-value, limits[name], 'scaling '+name)
            for name, value in expected.items()}


def archive():
    result = {}
    for r in read('r339/budgets.csv'):
        if r['resolution'] != 'fine':
            continue
        v = {k: float(r[k]) for k in (*FLOORS, 'area_mm2', 'level_s')}
        factor = -1e6/v['level_s']
        v['flow_mm2_s'] = factor*(float(r['stretch'])+float(r['advection']))
        v['viscous_mm2_s'] = factor*float(r['diffusion'])
        result[float(r['gap_mm']), int(r['paired']), float(r['fraction']), r['origin']] = v
    require(len(result) == 24, 'incomplete R339')
    return result


def variants(sections, origin, f, scale):
    for axis, values in [('fine', (None,)), *VARIATIONS.items()]:
        if axis == 'divisor':
            continue
        for v in values:
            orders = FINE if axis == 'fine' else replace(FINE, **{axis: v})
            section = sections[orders.source]
            center = section.peak if origin == 'peak' else section.origin
            divisors = (FINE.divisor, *VARIATIONS['divisor']) if axis == 'fine' else (FINE.divisor,)
            for divisor, row in zip(divisors, measurements(section, center, f, scale, orders, divisors),
                                    strict=True):
                if divisor != FINE.divisor:
                    yield f'divisor_{divisor}', row
                else:
                    yield 'fine' if axis == 'fine' else f'{axis}_{v}', row


def comparison(label, f, single, pair):
    difference = {k: pair[k] + (v if k.startswith('error_') else -v) for k, v in single.items()}
    for mode, rates in [('isolated', single), ('pair', pair), ('difference', difference)]:
        signs = {'sign_'+k: resolved(rates[k], rates['error_'+k]) for k in LIMITS}
        yield dict(release=label, fraction=f, case=mode, **rates, **signs)


def run(folder: Path):
    cases = inputs()
    previous = archive()
    folder.mkdir()
    controls = dict(gaussian=[], geometry={}, peaks={}, references=[], scaling=[])
    seen = set()
    for case, _ in cases.values():
        if (case.core, case.gamma) not in seen:
            controls['gaussian'].extend(gaussian(case))
            seen.add((case.core, case.gamma))
    save_json(folder/'controls.json', controls)
    profiles, errors, results = [], [], []
    nominal = {}
    for label, (case, saved) in cases.items():
        controls['geometry'][label] = dict(**asdict(case), **case.bounds())
        peaks = controls['peaks'][label] = {}
        singles = {}
        for paired in (False, True):
            sections = {n: FacingSection(case, paired, n)
                        for n in (*VARIATIONS['source'], FINE.source)}
            if not paired:
                iso = sections[FINE.source]
                scale = iso.vorticity(iso.origin[None])[0, 1]
                controls['geometry'][label]['scale_s'] = scale
            mode = 'pair' if paired else 'isolated'
            peaks[mode] = peak_check(sections, saved)
            save_json(folder/'controls.json', controls)
            for f in FRACTIONS:
                groups = {}
                for origin in ('peak', 'line'):
                    meta = dict(release=label, case=mode, origin=origin)
                    rows = groups[origin] = {}
                    for name, row in variants(sections, origin, f, scale):
                        profiles.append(dict(**meta, resolution=name, **row))
                        require(np.isfinite(list(row.values())).all(), 'nonfinite budget')
                        if name == 'fine':
                            write_csv(folder/'budgets.csv', profiles)
                            verify_budget(row, case.gamma)
                            key = paired, f, origin
                            if label == 'nominal':
                                nominal[key] = row
                            check = dict(**meta, fraction=f)
                            if label in ('nominal', 'gap_high'):
                                ref = previous[case.gap*1000, paired, f, origin]
                                controls['references'].append(dict(**check, source='R339', **reference(row, ref)))
                            if label.startswith(('gap', 'tilt')) and not paired:
                                controls['references'].append(dict(**check, source='isolated',
                                                                   **reference(row, nominal[key])))
                            if label.startswith('gamma'):
                                k = case.gamma/cases['nominal'][0].gamma
                                controls['scaling'].append(dict(**check, factor=k,
                                                                **scaling(row, nominal[key], k)))
                        rows[name] = row
                summary, breakdown = summarize(groups)
                for origin, charges in breakdown.items():
                    for term, values in charges.items():
                        errors.append(dict(release=label, case=mode, fraction=f,
                                           origin=origin, term=term, **values))
                if paired:
                    results.extend(comparison(label, f, singles[f], summary))
                else:
                    singles[f] = summary
                print(label, mode, f, summary['area_rate_mm2_s'], flush=True)
            write_csv(folder/'budgets.csv', profiles)
            write_csv(folder/'uncertainty.csv', errors)
            save_json(folder/'controls.json', controls)
            if paired:
                write_csv(folder/'rates.csv', results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
