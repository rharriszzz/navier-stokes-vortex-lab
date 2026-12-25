"""Signed point-reading terms at both origins, with checks across grid phases."""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import product

import numpy as np

from . import ring_grid_check as grid, ring_width_bound as joint
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_gap_point import (FULL, POINT, charges, cost, interpolation_cost, moment_bounds,
                             response, total)
from .ring_gap_remainder import settings
from .ring_gap_width import LABEL
from .ring_grid import SHIFT
from .ring_map_check import SETTINGS
from .ring_mean_range_check import BINS
from .ring_mixed import FLOOR, ORDER
from .ring_mixed_check import MID as MOMENT_MID, cuts
from .ring_offsets import ANGLES, DIRECTIONS, PHASES
from .ring_offsets_check import MID, fixed
from .ring_phase import AxisCuts
from .ring_phase_chord import interpolate, phases_near_turns
from .ring_radius import require, within
from .ring_sides import SIDES
from .ring_width_range import spectra
from .ring_width_range_check import POINTS

MOMENTS = ('constant', 'mixed', 'uncentered')
CHECKS = ('alternate', 'gauss', 'drift', 'period', 'combined')


def moments(o, sources, tables):
    """R369 settings with exact sums and no full-width means."""
    groups = {}
    for origin in ORIGINS:
        meta = dict(**o.meta(), origin=origin)
        rows = groups[origin] = {}
        for name, patch, curve, angles, independent in settings(o, sources, origin):
            data = joint.moments(patch, curve, angles, independent)
            row = rows[name] = moment_bounds(patch, curve, data)
            previous = joint.enclosure(patch, curve, data, POINT)[FULL]
            discrepancy = within([row[k]-previous[k] for k in MOMENTS], FLOOR, 'moment contraction')
            # Keep the larger of both floating and exact reductions, including
            # the old spatial allowance. This is one charge on values.
            row['spatial'] = max(previous['remainder'], row['spatial'])
            for key, poly in [('mixed', 'mixed_poly'), ('uncentered', 'raw_poly')]:
                before = previous[key+'_poly']
                row[poly] = max(before, row[poly])
                row[key] = max(previous[key], cost(row[poly], row['spatial']))
            tables['moment_budgets'].append(dict(**meta, setting=name, angles=angles,
                order=len(data.rms), degree=data.degree, contraction=discrepancy, **row))
            if name == 'fine':
                fine = data
                for i, j in product(range(ORDER), repeat=2):
                    tables['moments'].append(dict(**meta, x_mode=i, z_mode=j,
                        mean=data.means[i, j], rms=data.rms[i, j]))
            if independent:
                err = within([data.means-fine.means, data.rms-fine.rms], 1e-9, 'moment projection')
                tables['projection'].append(dict(**meta, displacement=.5, samples=angles,
                                                  maximum=err, degree=data.degree))
    result = {}
    for term in MOMENTS:
        a, b = (groups[k]['fine'][term] for k in ORIGINS)
        shift = within(a-b, FLOOR, 'moment origins')
        details = []
        for origin, rows in groups.items():
            def change(name):
                return within(rows['fine'][term]-rows[name][term], FLOOR, 'moment '+name)
            parts = {k: change(f'{k}_{n}') for k, n in MOMENT_MID.items()}
            contractions = [r['contraction'] for r in tables['moment_budgets']
                            if r['side'] == o.side and r['origin'] == origin]
            charges = dict(floor=FLOOR, independent=change('independent'), **parts,
                           contraction=max(contractions), rounding=rows['fine']['rounding'])
            details.append(dict(**o.meta(), origin=origin, term=term, **charges,
                                subtotal=cost(*charges.values())))
        error = cost(max(r['subtotal'] for r in details), shift)
        result[term] = Interval.around(a, error)
        tables['moment_uncertainty'].extend(dict(**r, shift=shift, total=error) for r in details)
    tables['rims'].append(dict(**o.meta(), **grid.columns(**result)))
    return result, {k: group['fine'] for k, group in groups.items()}


def split_checks(source, curve, phases, series, budgets, fine, meta, tables):
    """Probe each of the four contributions by independent, grid-split integration."""
    change = source.coefficients.copy()
    change[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=change)
    cache = AxisCuts()
    trials = {f'prior_{i}': p for i, p in enumerate(POINTS)}
    trials.update(zip(('minimum', 'maximum', 'wrap'), phases_near_turns(curve), strict=True))
    trials.update(phases)
    worst = [dict(nearest=0., split=0., **dict.fromkeys(CHECKS, 0.)) for _ in DIRECTIONS]
    for trial, phase in trials.items():
        knots = cuts(curve, phase, cache)
        shifted = np.array(phase)+[3., -2.]

        def evaluate(patch=source, place=phase, order=12, independent=True):
            return joint.split(patch, curve, knots, place, order, independent, POINT)[FULL]

        direct = evaluate()
        alternatives = (evaluate(independent=False), evaluate(order=8), evaluate(moved),
                        evaluate(place=shifted), evaluate(moved, shifted))
        changes = {k: abs(v-direct) for k, v in zip(CHECKS, alternatives, strict=True)}
        within(list(changes.values()), FLOOR, 'split terms')
        within([changes[k] for k in CHECKS[2:]], 1e-8, 'drift and relabeling')
        within(direct[0]-fine['constant'], FLOOR, 'split constant')
        require(abs(direct[-1]) < fine['mixed_poly'], 'split mixed term')
        info = dict(**meta, trial=trial, phase_x=phase[0], phase_z=phase[1])
        for j, part in enumerate(joint.PARTS):
            error = {k: v[j] for k, v in changes.items()}
            tables['parts'].append(dict(**info, part=part, direct=direct[j], **error,
                                        subtotal=cost(FLOOR, *error.values())))
        for d, t in enumerate(phase):
            u = series[d]
            position = t*PHASES
            left = int(position) % PHASES
            weight = position-int(position)
            node = round(position) % PHASES
            value = direct[1+d]
            estimate = interpolate(u, t)
            allowed = interpolation_cost(budgets[d], t)
            discrepancy = within(estimate-value, allowed, 'chord probe')
            nearest_limit = allowed if not weight else budgets[d]['nearest_total']
            near = within(u[node]-value, nearest_limit, 'nearest probe')
            checks = dict(nearest=near, split=discrepancy, **{k: v[1+d] for k, v in changes.items()})
            within(list(checks.values()), FLOOR, 'probe refinement')
            for k, v in checks.items():
                worst[d][k] = max(worst[d][k], v)
            tables['probes'].append(dict(**info, axis=DIRECTIONS[d], phase=t, left=left,
                weight=weight, first=u[left], second=u[(left+1) % PHASES], estimate=estimate,
                direct=value, limit=allowed, node=node, nearest_limit=nearest_limit, **checks))
    return worst


def refinements(o, sources, origin, primary, fine, tables):
    """All R370 settings. Compare only common knots on coarser phase meshes."""
    changes = {}

    def setting(name, pair, angles=ANGLES, phases=PHASES, shifted=False):
        delta = changes[name] = []
        for d, spectrum in enumerate(pair):
            values = fine[d] if name == 'fine' else response(spectrum, angles, phases, shifted)
            gap = abs(fine[d][::PHASES//phases]-values).max()
            delta.append(gap)
            tables['budgets'].append(dict(**o.meta(), origin=origin, axis=DIRECTIONS[d],
                setting=name, angles=angles, phases=phases, degree=spectrum.degree,
                discarded=spectrum.discarded, minimum=values.min(), maximum=values.max(),
                change=gap, digest=sha256(values.astype('<f8').tobytes()).hexdigest()))

    setting('fine', primary)
    for name, setup in SETTINGS.items():
        if name != 'fine':
            setting(name, spectra(sources[setup.source, ORDER], o.curves[origin, name],
                                  ratio_squared=POINT))
    curve = o.curves[origin, 'fine']
    for n in (24, 28):
        setting(f'order_{n}', spectra(sources[FINE.source, n], curve, ratio_squared=POINT))
    for n in (ANGLES//4, ANGLES//2):
        setting(f'angles_{n}', primary, angles=n)
    for n in (PHASES//4, PHASES//2):
        setting(f'phases_{n}', primary, phases=n)
    setting('independent', spectra(sources[FINE.source, ORDER], curve, True, POINT), shifted=True)
    return changes


@dataclass(frozen=True)
class Response:
    values: np.ndarray
    charges: dict
    error: float

    def at(self, phase):
        v = interpolate(self.values, phase)
        return Interval.around(v, cost(self.error, interpolation_cost(self.charges, phase)))


def two_axes(o, sources, moments_by_origin, phases, tables):
    source = sources[FINE.source, ORDER]
    series, costs, details = {}, {}, {}
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        for k, v in enumerate(curve.c):
            tables['harmonics'].append(dict(**meta, k=k, real=v.real, imag=v.imag))
        primary = spectra(source, curve, ratio_squared=POINT)
        fine = series[origin] = [response(s) for s in primary]
        bounds = costs[origin] = []
        for name, spec in zip(DIRECTIONS, primary, strict=True):
            row, modes = charges(curve, spec)
            bounds.append(row)
            tables['charges'].append(dict(**meta, axis=name, **row))
            tables['mode_charges'].extend(dict(**meta, axis=name, **r) for r in modes)
        checks = split_checks(source, curve, phases, fine, bounds, moments_by_origin[origin],
                              meta, tables)
        changes = refinements(o, sources, origin, primary, fine, tables)
        for d, axis in enumerate(DIRECTIONS):
            last = {k: within(changes[f'{k}_{n}'][d], FLOOR, 'axis '+k) for k, n in MID.items()}
            independent = within(changes['independent'][d], FLOOR, 'alternate axis projection')
            # Preserve both nearest-node and chord checks via their maximum.
            split = max(checks[d]['nearest'], checks[d]['split'])
            terms = dict(floor=FLOOR, independent=independent, **last, split=split,
                         **{k: checks[d][k] for k in CHECKS})
            details[origin, d] = dict(**meta, axis=axis, **terms, subtotal=cost(*terms.values()))
    result = []
    for d in range(2):
        shift = within(series['peak'][d]-series['line'][d], FLOOR, 'axis origin')
        parts = [details[k, d] for k in ORIGINS]
        error = cost(max(r['subtotal'] for r in parts), shift)
        tables['uncertainty'].extend(dict(**r, shift=shift, total=error) for r in parts)
        result.append(Response(series['peak'][d], costs['peak'][d], error))
    return result


def contrast(d, pair, scale, tables):
    """Subtract facing minus far at the same phase before taking either extremum."""
    require(scale.sign == 'negative', 'negative scale')
    a, b = [pair[side][d] for side in SIDES]
    values = a.values-b.values
    meta = dict(release=LABEL, axis=DIRECTIONS[d])
    # The extrema are rounded subtractions. Enclose both subtractions before
    # applying the negative scale. The common uncertainty applies at every knot.
    error = cost(a.error, b.error)
    charge = cost(a.charges['total'], b.charges['total'])
    for i, group in enumerate(np.split(values, BINS)):
        start = i*len(group)
        tables['sectors'].append(dict(**meta, start=start/PHASES, count=len(group), first=group[0],
            minimum=group.min(), maximum=group.max(), argmin=int(start+group.argmin()),
            argmax=int(start+group.argmax())))
    low, high = [total(Interval.enclose(v, v, v), Interval.around(0., error))
                 for v in (values.min(), values.max())]
    for k, limit in [(values.argmin(), low), (values.argmax(), high)]:
        exact = F(a.values[k])-F(b.values[k])
        require(F(limit.low) <= exact-F(error) and F(limit.high) >= exact+F(error),
                'rounded knot contrast')
    left, right, extra = scale*high, scale*low, abs(scale)*fixed(charge)
    tables['ranges'].append(dict(**meta, uncertainty=error, charge=charge,
        **grid.columns(minimum=low, maximum=high, low_pct=left, high_pct=right, allowance=extra)))
    return left, right, extra
