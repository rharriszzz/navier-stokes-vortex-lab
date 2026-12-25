"""Integrate the signed one-direction terms of the width derivative at λ = 0."""
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256

import numpy as np

from . import ring_slope_axes as axes, ring_grid_check as grid
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_gap_point import cost, interpolation_cost, total
from .ring_gap_point_axes import Response
from .ring_gap_width import FULL
from .ring_grid import SHIFT
from .ring_map_check import SETTINGS
from .ring_mean_range_check import BINS
from .ring_mixed import FLOOR, ORDER, upper
from .ring_mixed_check import cuts
from .ring_offsets import ANGLES, DIRECTIONS, PHASES
from .ring_offsets_check import MID, fixed
from .ring_phase import AxisCuts
from .ring_phase_chord import interpolate, phases_near_turns
from .ring_radius import require, within
from .ring_sides import SIDES
from .ring_signed_charges import charges
from .ring_width_range_check import POINTS

CHECKS = ('alternate', 'gauss', 'drift', 'period', 'combined')


def split_checks(source, curve, sites, series, bounds, meta, tables):
    """Use the original R374 probe thresholds even with the new upward guards."""
    trials = {f'prior_{i}': p for i, p in enumerate(POINTS)}
    trials.update(zip(('minimum', 'maximum', 'wrap'), phases_near_turns(curve), strict=True))
    trials.update(sites)
    require(len(trials) == 15, 'axis probe inventory')
    change = source.coefficients.copy()
    change[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=change)
    worst = [dict(split=0., **dict.fromkeys(CHECKS, 0.)) for _ in DIRECTIONS]
    cache = AxisCuts()
    for name, phase in trials.items():
        points = cuts(curve, phase, cache)
        shifted = np.array(phase)+[3., -2.]

        def value(patch=source, place=phase, order=12, independent=True):
            return axes.split(patch, curve, points, place, order, independent)[:, FULL]

        direct = value()
        others = (value(independent=False), value(order=8), value(moved),
                  value(place=shifted), value(moved, shifted))
        changes = {k: abs(v-direct) for k, v in zip(CHECKS, others, strict=True)}
        within(list(changes.values()), FLOOR, 'axis splits')
        within([changes[k] for k in CHECKS[2:]], 1e-8, 'axis drift and relabeling')
        for d, t in enumerate(phase):
            pos = t*PHASES
            i = int(pos) % PHASES
            v = series[d]
            prediction = interpolate(v, t)
            key = 'original_knot' if pos.is_integer() else 'original_total'
            limit = bounds[d][key]
            require(limit <= interpolation_cost(bounds[d], t), 'smaller analytic allowance')
            diff = within(prediction-direct[d], limit, 'axis interpolation')
            within(diff, FLOOR, 'axis split')
            errors = dict(split=diff, **{k: delta[d] for k, delta in changes.items()})
            for k, error in errors.items():
                worst[d][k] = max(worst[d][k], error)
            tables['probes'].append(dict(**meta, axis=DIRECTIONS[d], trial=name, phase=t,
                left=i, weight=pos-int(pos), first=v[i], second=v[(i+1) % PHASES],
                expected=direct[d], prediction=prediction, limit=limit, **errors))
    return worst


def refine(o, sources, origin, primary, fine, tables):
    """Compare only shared phase knots, using the full inverse throughout."""
    changes = {}

    def setting(name, spectra, angles=ANGLES, phases=PHASES, shifted=False):
        changes[name] = []
        for d, spec in enumerate(spectra):
            v = fine[d] if name == 'fine' else axes.response(spec, angles, phases, shifted)[FULL]
            delta = upper(abs(fine[d][::PHASES//phases]-v).max())
            changes[name].append(delta)
            tables['budgets'].append(dict(**o.meta(), origin=origin, axis=DIRECTIONS[d],
                index=FULL, setting=name, angles=angles, phases=phases, degree=spec.degree,
                discarded=spec.discarded, minimum=v.min(), maximum=v.max(), change=delta,
                digest=sha256(v.astype('<f8').tobytes()).hexdigest()))

    setting('fine', primary)
    curve = o.curves[origin, 'fine']
    for name, setup in SETTINGS.items():
        if name != 'fine':
            setting(name, axes.spectra(sources[setup.source, ORDER], o.curves[origin, name]))
    for n in (24, 28):
        setting(f'order_{n}', axes.spectra(sources[FINE.source, n], curve))
    for n in (ANGLES//4, ANGLES//2):
        setting(f'angles_{n}', primary, angles=n)
    for n in (PHASES//4, PHASES//2):
        setting(f'phases_{n}', primary, phases=n)
    setting('independent', axes.spectra(sources[FINE.source, ORDER], curve, True), shifted=True)
    return changes


def measure(o, sources, sites, tables):
    """Keep the larger subtotal over both origins plus their full difference."""
    source = sources[FINE.source, ORDER]
    groups, bounds, details = {}, {}, {}
    for origin in ORIGINS:
        meta = dict(**o.meta(), origin=origin, index=FULL)
        curve = o.curves[origin, 'fine']
        primary = axes.spectra(source, curve)
        fine = groups[origin] = [axes.response(s)[FULL] for s in primary]
        bounds[origin] = []
        for name, spec in zip(DIRECTIONS, primary, strict=True):
            row, terms = charges(curve, spec)
            bounds[origin].append(row)
            tables['charges'].append(dict(**meta, axis=name, **row))
            tables['mode_charges'].extend(dict(**meta, axis=name, **r) for r in terms)
        checks = split_checks(source, curve, sites, fine, bounds[origin], meta, tables)
        changes = refine(o, sources, origin, primary, fine, tables)
        for d, name in enumerate(DIRECTIONS):
            last = {k: within(changes[f'{k}_{n}'][d], FLOOR, 'axis '+k) for k, n in MID.items()}
            alternate = within(changes['independent'][d], FLOOR, 'axis projection')
            terms = dict(floor=FLOOR, independent=alternate, **last, **checks[d])
            details[origin, d] = dict(**meta, axis=name, **terms, subtotal=cost(*terms.values()))
    result = []
    for d in range(2):
        shift = upper(within(groups['peak'][d]-groups['line'][d], FLOOR, 'axis origin'))
        items = [details[g, d] for g in ORIGINS]
        error = cost(max(r['subtotal'] for r in items), shift)
        tables['uncertainty'].extend(dict(**r, shift=shift, total=error) for r in items)
        result.append(Response(groups['peak'][d], bounds['peak'][d], error))
    return result


def contrast(label, direction, pair, scale, tables):
    """Subtract at common phase, then take extrema. Negative scale reverses order."""
    require(scale.sign == 'negative', 'negative scale')
    facing, far = [pair[side][direction] for side in SIDES]
    x, y = facing.values, far.values
    require(x.shape == y.shape == (PHASES,), 'common phase grid')
    v = x-y
    meta = dict(release=label, axis=DIRECTIONS[direction], index=FULL)
    error = cost(facing.error, far.error)
    charge = cost(facing.charges['total'], far.charges['total'])
    for i, group in enumerate(np.split(v, BINS)):
        start = i*len(group)
        a, b = (int(start+k) for k in (group.argmin(), group.argmax()))
        tables['sectors'].append(dict(**meta, start=start/PHASES, count=len(group),
            first=group[0], minimum=v[a], maximum=v[b], argmin=a, argmax=b,
            facing_min=x[a], far_min=y[a], facing_max=x[b], far_max=y[b],
            digest=sha256(group.astype('<f8').tobytes()).hexdigest()))
    limits = []
    for i in (v.argmin(), v.argmax()):
        enclosed = Interval.enclose(v[i], v[i], v[i])
        limit = total(enclosed, Interval.around(0., error))
        exact = F(x[i])-F(y[i])
        require(F(limit.low) <= exact-F(error) and F(limit.high) >= exact+F(error),
                'short knot contrast')
        limits.append(limit)
    lo, hi = limits
    left, right, allowance = scale*hi, scale*lo, abs(scale)*fixed(charge)
    tables['ranges'].append(dict(**meta, uncertainty=error, charge=charge,
        **grid.columns(minimum=lo, maximum=hi, low_pct=left, high_pct=right, allowance=allowance)))
    return left, right, allowance
