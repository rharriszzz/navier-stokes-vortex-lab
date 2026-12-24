"""A two-dimensional signed test of the R369 interaction at every assumed width."""
import argparse
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import product
import json
from math import fsum
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_joint_shifts as joint
from . import ring_width_bound_check as old, ring_width_range_check as previous
from .ring_average import SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import SHIFT, TrigRim, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound_check import probes
from .ring_mean_modes import REACH
from .ring_mixed import FLOOR, H, ORDER, rim_data, upper
from .ring_mixed_check import cuts
from .ring_offsets import ANGLES, DIRECTIONS, PHASES
from .ring_offsets_check import MID, add
from .ring_phase import AxisCuts
from .ring_phase_chord import phases_near_turns
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_transfer_check import agreement
from .ring_width_modes import combine, mode_data

LABEL = old.LABEL
P = joint.KNOTS
SECTORS = 8
LEVELS = dict(MID, phases=P//2)
SITES = {k: tuple(v/PHASES for v in point) for k, point in old.SITES.items()}


def inputs():
    study.verify_manifest('r372', 75)
    study.verify_manifest('r371', 147)
    refs, interaction, sites, estimates, matched = previous.inputs()
    bounds = read('r371/bounds.csv')
    require(len(bounds) == 3, 'R371 inventory')
    for q, row in enumerate(bounds):
        for k in ('constant', 'mixed'):
            require(saved_interval(row, k) == saved_interval(interaction[q], k), 'R369 '+k)
    ranges = read('r371/ranges.csv')
    marginals = [[tuple(saved_interval(r, name) for name in ('low_pct', 'high_pct', 'allowance'))
                  for r in ranges if r['axis'] == d] for d in DIRECTIONS]
    test = dict(bounds=[], decisions=[], crossings=[])
    controls = previous.enclose(LABEL, refs.exact[LABEL], interaction, marginals, test)
    previous.decisions_for(controls, test)
    for name, rows in test.items():
        for r, s in zip(rows, read('r371/'+name+'.csv'), strict=True):
            require({k: str(v) for k, v in r.items()} == s, 'R371 '+name)
    return refs, interaction, sites, estimates, matched, marginals


def manufactured():
    """The x⁴ z⁴ interaction uses only the product of the two centered fourth modes."""
    center = np.array([.061, -.017])
    direction = np.array([1., -.4])
    source = SquareSource.sample(center, 10,
        lambda p: SHIFT+(p[:, 0]*p[:, 1])[:, None]**4*direction)
    cubic = SquareSource.sample(center, 10, lambda p: p**3+p[:, ::-1]+SHIFT)
    d = mode_data(10)['center']
    reach = float(REACH)
    records = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        null = within(joint.grid(joint.expansion(cubic, curve)), 1e-11, 'cubic interaction')
        data = joint.expansion(source, curve)
        primary = joint.grid(data)
        gates = joint.charges(curve, data)
        alt = joint.grid(joint.expansion(source, curve, True), shifted=True)
        for phase in [(.125, .625), (.3422, .519), (1-.5/P, .5/P)]:
            points = cuts(curve, phase, AxisCuts())
            theta, w = quadrature(points, 12)
            pos, normal = rim_data(curve, theta)
            def fourth(t):
                return np.array([8*old.quartic(t, b)/reach**4-8*(1-b)/(12*reach**2)-d[b, 4]
                                 for b in (0, 1)])
            x, z = [fourth(t) for t in ((pos/H-phase) % 1.).T]
            result = (H*reach)**8/64*(combine(x[:, None]*z[None, :]) @ (w*(normal @ direction)))
            split = joint.split(source, curve, points, phase)
            direct = joint.interpolate(primary, phase)
            other = joint.interpolate(alt, phase)
            require(np.max(abs(result)) > 1e-8, 'degenerate disk probe')
            for q, r in enumerate(gates):
                limit = r[charge_key(phase)]
                discrepancy = within(split[:, q]-result[q], 1e-10, 'disk fourth mode')
                error = within([direct[q]-result[q], other[q]-result[q]], limit, 'disk joint')
                records.append(dict(normal_y=sign, index=q, x=phase[0], z=phase[1],
                    exact=result[q], estimate=direct[q], independent=other[q], discrepancy=discrepancy,
                    error=error, limit=limit, cubic=null))
    return records


def charge_key(phase):
    return 'knot' if all((t*P).is_integer() for t in phase) else 'total'


def direct_checks(source, curve, fine, limits, tail, meta, tables):
    labels = {f'prior_{i}': v for i, v in enumerate(previous.POINTS)}
    labels.update(zip(('minimum', 'maximum', 'wrap'), phases_near_turns(curve, P), strict=True))
    labels.update(SITES)
    require(len(labels) == 14, 'probe inventory')
    cache = AxisCuts()
    moved = source.coefficients.copy()
    moved[:, 0, 0] += SHIFT
    drifted = replace(source, coefficients=moved)
    worst = np.zeros((3, 4))
    for name, phase in labels.items():
        points = cuts(curve, phase, cache)
        sample = joint.interpolate(fine, phase)
        primary = joint.split(source, curve, points, phase)
        approx = joint.split(source, curve, points, phase, independent=False)
        coarse = joint.split(source, curve, points, phase, order=8)
        drift = joint.split(drifted, curve, points, np.array(phase)+[3., -2.])
        for q in range(3):
            block, full = primary[:, q]
            limit = limits[q][charge_key(phase)]
            diff = within(sample[q]-block, limit, 'joint quadrature')
            extra = within(full-block, tail[q]['outside'], 'joint complement')
            require(abs(full-sample[q]) <= limit+tail[q]['outside'], 'joint enclosure')
            alt, gauss, period = (within(primary[:, q]-y[:, q], tol, name+' '+label)
                for y, tol, label in [(approx, FLOOR, 'alternate'), (coarse, FLOOR, 'Gauss'),
                                      (drift, 1e-8, 'periodic drift')])
            errors = [diff, alt, gauss, period]
            within(errors, FLOOR, 'joint probes')
            worst[q] = np.maximum(worst[q], errors)
            tables['probes'].append(dict(**meta, trial=name, index=q, phase_x=phase[0],
                phase_z=phase[1], sample=sample[q], block=block, full=full, difference=diff,
                limit=limit, omitted=extra, outside=tail[q]['outside'], alternate=alt, gauss=gauss,
                drift=period))
    return worst


@dataclass(frozen=True)
class Result:
    surface: np.ndarray
    charges: list
    tail: list
    errors: list

    def cost(self, q, key='total'):
        return upper(self.charges[q][key]+self.tail[q]['tail'])

    def at(self, q, phase):
        value = joint.interpolate(self.surface[q], phase)
        return Interval.around(value, upper(self.cost(q, charge_key(phase))+self.errors[q]))


def measure(o, sources, tables):
    original = {(r['origin'], int(r['index'])): r for r in read('r369/budgets.csv')
                if r['side'] == o.side and r['setting'] == 'fine'}
    sensitivity = {int(r['index']): float(r['total']) for r in read('r369/uncertainty.csv')
                   if r['side'] == o.side and r['term'] == 'mixed' and r['origin'] == 'peak'}
    groups, tails, analytic, subtotals = {}, {}, {}, {}
    for origin in ORIGINS:
        source, curve = sources[FINE.source, ORDER], o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        data = joint.expansion(source, curve)
        fine = groups[origin] = joint.grid(data)
        tail = tails[origin] = joint.complement(source, curve, data)
        cost = analytic[origin] = joint.charges(curve, data)
        for q in range(3):
            ref = original[origin, q]
            change = within(tail[q]['full']-float(ref['mixed']), 1e-11, 'previous RMS')
            require(tail[q]['spatial'] == float(ref['remainder']), 'spatial remainder')
            tables['tails'].append(dict(**meta, **tail[q], previous=ref['mixed'], discrepancy=change))
            tables['charges'].append(dict(**meta, **cost[q]))
            require(abs(fine[q]).max() < tail[q]['block']+cost[q]['knot'], 'RMS block')
        checks = direct_checks(source, curve, fine, cost, tail, meta, tables)
        changes = {}

        def setting(name, patch=source, rim=curve, series=None, angles=ANGLES, knots=P,
                    independent=False):
            if series is None:
                series = joint.expansion(patch, rim, independent)
            other = fine if name == 'fine' else joint.grid(series, angles, knots, independent)
            rest = joint.complement(patch, rim, series)
            step = P//knots
            maxima = np.max(abs(fine[:, ::step, ::step]-other), axis=(1, 2))
            changes[name] = []
            for q, row in enumerate(other):
                delta = abs(tail[q]['tail']-rest[q]['tail'])
                change = upper(maxima[q]+delta)
                changes[name].append(change)
                tables['budgets'].append(dict(**meta, index=q, setting=name, order=len(series.moments.rms),
                    angles=angles, knots=knots, degree=series.moments.degree, discarded=series.discarded,
                    minimum=row.min(), maximum=row.max(), tail=rest[q]['tail'], grid_change=maxima[q],
                    tail_change=delta, change=change, digest=sha256(row.astype('<f8').tobytes()).hexdigest()))

        setting('fine', series=data)
        for name, setting_data in SETTINGS.items():
            if name != 'fine':
                setting(name, sources[setting_data.source, ORDER], o.curves[origin, name])
        for n in (24, 28):
            setting(f'order_{n}', sources[FINE.source, n])
        for n in (ANGLES//4, ANGLES//2):
            setting(f'angles_{n}', series=data, angles=n)
        for n in (P//4, P//2):
            setting(f'phases_{n}', series=data, knots=n)
        setting('independent', independent=True)
        for q in range(3):
            check = dict(zip(('split', 'alternate', 'gauss', 'drift'), checks[q], strict=True))
            last = {k: within(changes[f'{k}_{n}'][q], FLOOR, 'joint '+k) for k, n in LEVELS.items()}
            alt = within(changes['independent'][q], FLOOR, 'joint independent')
            items = dict(**check, **last, independent=alt)
            subtotals[origin, q] = dict(**meta, index=q, **items, subtotal=upper(fsum(items.values())))
    errors = []
    for q in range(3):
        shift = np.max(abs(groups['peak'][q]-groups['line'][q]))
        delta = abs(tails['peak'][q]['tail']-tails['line'][q]['tail'])
        difference = within(upper(shift+delta), FLOOR, 'joint origin')
        details = [subtotals[r, q] for r in ORIGINS]
        previous_budget = sensitivity[q]
        require(previous_budget >= FLOOR, 'lost floor')
        total = upper(fsum([previous_budget, difference, max(r['subtotal'] for r in details)]))
        errors.append(total)
        tables['uncertainty'].extend(dict(**r, grid_shift=shift, tail_shift=delta,
            shift=difference, previous=previous_budget, total=total) for r in details)
    return Result(groups['peak'], analytic['peak'], tails['peak'], errors)


def summarize_sectors(surface, q, tables):
    """Retain both extremes and their coordinates for every nonoverlapping tile."""
    step = P//SECTORS
    require(step*SECTORS == P and surface.shape == (P, P), 'joint sector shape')
    for a, b in product(range(0, P, step), repeat=2):
        sub = surface[a:a+step, b:b+step]
        i, j = np.unravel_index(sub.argmin(), sub.shape)
        k, l = np.unravel_index(sub.argmax(), sub.shape)
        tables['sectors'].append(dict(index=q, x=a, z=b, size=step, first=sub[0, 0],
            minimum=sub[i, j], min_x=a+i, min_z=b+j, maximum=sub[k, l], max_x=a+k, max_z=b+l))


def comparison(refs, measured, interaction, tables):
    factor = refs.factor
    effect = saved_interval(refs.exact[LABEL], 'effect')
    require(effect.sign == 'negative' and factor.sign == 'positive', 'scale')
    f, b = (measured[s] for s in SIDES)
    updated = []
    for q, row in enumerate(interaction):
        surface = f.surface[q]-b.surface[q]
        summarize_sectors(surface, q, tables)
        error = upper(f.errors[q]+b.errors[q])
        cost = upper(f.cost(q)+b.cost(q))
        low = Interval.around(surface.min(), error)
        high = Interval.around(surface.max(), error)
        value = upper(np.max(abs(surface))+cost)
        absolute = Interval.around(value, error)
        prior = saved_interval(row, 'mixed')
        current = study.PERCENT*(factor*absolute)/abs(effect)
        # This is an allowance on both signs. No divisor or sign uses a small mixed value.
        tables['interaction'].append(dict(index=q, facing=f.cost(q), far=b.cost(q), cost=cost,
            sensitivity=error, **study.columns(minimum=low, maximum=high, absolute=absolute,
                previous=prior, mixed=current, decrease=prior-current)))
        updated.append({**row, **study.columns(mixed=current)})
    return updated


def verify_sites(refs, sites, estimates, surfaces, controls, tables):
    factor = refs.factor
    effect = saved_interval(refs.exact[LABEL], 'effect')
    axes = {(r['site'], r['side'], int(r['index']), r['axis']): saved_interval(r, 'estimate')
            for r in read('r371/axis_checks.csv')}
    require(len(axes) == 36, 'R371 axes')
    for (site, q), previous_estimate in estimates.items():
        nets = []
        for side in SIDES:
            k = (site, side, q)
            old_row = sites[k]
            m = surfaces[side].at(q, SITES[site])
            observed = saved_interval(old_row, 'mixed')
            diff = agreement(m, observed, FLOOR, 'direct mixed')
            net = add(saved_interval(old_row, 'base'), saved_interval(old_row, 'constant'),
                      *(axes[*k, axis] for axis in DIRECTIONS), m)
            direct = saved_interval(old_row, 'direct')
            change = agreement(net, direct, 6*FLOOR, 'direct rim')
            tables['rims'].append(dict(site=site, side=side, index=q, **study.columns(mixed=m,
                observed=observed, difference=diff, rebuilt=net, direct=direct, discrepancy=change)))
            nets.append(net)
        corrected = factor*(nets[0]-nets[1])
        discrepancy = agreement(corrected, previous_estimate, 12*FLOOR*factor.high, 'direct estimate')
        pct = study.PERCENT*(previous_estimate-effect)/effect
        lo, hi = [col[q] for col in controls[:2]]
        require(lo.low <= pct.low <= pct.high <= hi.high, 'outside signed envelope')
        tables['checks'].append(dict(site=site, index=q, **study.columns(rebuilt=corrected,
            direct=previous_estimate, discrepancy=discrepancy, measured=pct, lower=lo, upper=hi)))


def run(folder: Path):
    refs, interaction, sites, estimates, matched, marginals = inputs()
    folder.mkdir()
    tables = {k: [] for k in ('tails', 'charges', 'probes', 'budgets', 'uncertainty', 'sectors',
        'interaction', 'bounds', 'rims', 'checks', 'endpoints', 'matched', 'crossings',
        'decisions', 'comparison')}
    checks = dict(geometry=[], direct=[], patches=[])
    disk = manufactured()
    surfaces = {}
    for o in outlines(refs, LABEL, checks):
        sources = release_patches(o, FINE.source)
        checks['patches'].append(probes(o, sources))
        surfaces[o.side] = measure(o, sources, tables)
        print(o.side, 'joint grid and complement verified', flush=True)
    original = json.loads((EVIDENCE/'r369/controls.json').read_text())
    require(json.loads(json.dumps(checks, allow_nan=False)) ==
            {k: original[k] for k in checks}, 'R369 controls changed')
    save_json(folder/'controls.json', dict(disk=disk, repeated='r369/controls.json'))
    updated = comparison(refs, surfaces, interaction, tables)
    controls = previous.enclose(LABEL, refs.exact[LABEL], updated, marginals, tables)
    previous.decisions_for(controls, tables)
    verify_sites(refs, sites, estimates, surfaces, controls, tables)
    previous.verify_endpoints(controls, matched, tables)
    for a, b in zip(read('r371/decisions.csv'), tables['decisions'], strict=True):
        m, n = (saved_interval(x, 'margin') for x in (a, b))
        tables['comparison'].append(dict(assumed_mm=a['assumed_mm'], previous=a['decision'],
            current=b['decision'], **study.columns(old=m, new=n, difference=n-m)))
    require(tuple(map(len, tables.values())) ==
            (12, 12, 168, 192, 12, 192, 3, 3, 18, 9, 10, 1, 3, 501, 501), 'joint inventory')
    for key, rows in tables.items():
        write_csv(folder/(key+'.csv'), rows)
    for r in tables['interaction']:
        print('interaction', r['index'], r['mixed'], r['high_mixed'], r['sign_mixed'])
    for r in tables['crossings']:
        print(r['test'], r['lower_mm'], r['upper_mm'], r['boundary'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
