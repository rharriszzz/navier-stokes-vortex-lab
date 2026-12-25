"""Bound what remains after retaining the two signed point-width series.

Units are mm²/s per unit squared true width ratio. The full-square inverse
uses endpoint 1 on each axis. Only product control FULL enters the transfer.
"""
from fractions import Fraction as F
from math import inf, nextafter

import numpy as np

from . import ring_fixed_rate as rate, ring_gap_remainder as gap
from . import ring_slope_axes as axes, ring_true_width as true
from .ring_far import ORIGINS
from .ring_gap_point import cost
from .ring_gap_width import FULL
from .ring_mixed import FLOOR, upper
from .ring_mixed_check import MID
from .ring_radius import require, within
from .ring_width_bound import moments


def products(data):
    """Exact Bernstein contractions of the four nonnegative differences.

    The mixed product, signed center and its guard are already protected
    by the independent integer contraction of R377.
    """
    n = len(data.rms)
    a, d = true.catalogue()[:2]
    changes = axes.differences()[0]
    da, dr = (v[1, :, :n] for v in changes['value'])
    dd, ds = (v[1, :, :n] for v in changes['rate'])
    av, dv = (abs(v.centers[1, :, :n]) for v in (a, d))
    r0, s0 = (np.broadcast_to(v.radii[1, 0, :n], shape)
              for v, shape in ((a, av.shape), (d, dv.shape)))
    return dict(rate_change=rate.contract(ds, data.rms, av),
                value_shift=rate.contract(s0, data.rms, da),
                value_change=rate.contract(dv, data.rms, dr),
                rate_shift=rate.contract(dd, data.rms, r0))


def protect(original, rounded, previous, exact):
    """Retain earlier charges and cover the exact sum including the center guard."""
    c, guard = previous['center'], previous['center_guard']
    require(c == original['center'] and previous['original_radius'] == original['previous']
            and previous['product'] >= original['mixed'], 'R377 center or mixed term')
    parts = {k: max(original[k], upper(rate.TURN_HIGH*x)) for k, x in exact.items()}
    parts['mixed'] = previous['product']
    require(tuple(parts) == gap.TERMS and min(*parts.values(), guard) >= 0,
            'invalid residual terms')
    difference = within([parts[k]-original[k] for k in parts], FLOOR, 'residual contractions')
    exact_sum = sum(map(F, parts.values()), F(guard))
    radius = max(rounded, upper(exact_sum))
    lo, hi = nextafter(c-radius, -inf), nextafter(c+radius, inf)
    require(F(radius) >= exact_sum and F(lo) < F(c)-exact_sum <= F(c)+exact_sum < F(hi)
            and lo <= original['lower'] and hi >= original['upper'], 'short residual endpoints')
    return dict(true_index=previous['true_index'], center=c, center_guard=guard,
                previous=previous['radius'], **parts, original_radius=original['radius'],
                rounded_radius=rounded, radius=radius, lower=lo, upper=hi, discrepancy=difference)


def enclosure(data):
    raw = axes.remainder(data)
    rounded = gap.corrected(raw)
    exact = products(data)
    old, protected, controls = rate.enclose(data)
    final = {key: rounded[key].copy() for key in ('lower', 'upper', 'center', 'radius')}
    records = []
    for i, prior in enumerate(controls):
        row = protect({k: float(v[FULL, i]) for k, v in raw.items()},
                      rounded['radius'][FULL, i], prior, {k: v[i] for k, v in exact.items()})
        records.append(row)
        for key in final:
            final[key][FULL, i] = row[key]
    require(len(records) == 32 and gap.check_sums(records) == 0, 'residual sum coverage')
    return (raw, rounded, final), (old, protected), controls, records


def change(a, b):
    """Keep the largest endpoint change through both rounds of protection."""
    def difference(x, y):
        # The maximum absolute difference is rounded up once, after reduction.
        return float(max(abs(x[k][FULL]-y[k][FULL]).max() for k in ('lower', 'upper')))
    before, rounded, after = (difference(x, y) for x, y in zip(a, b, strict=True))
    return dict(before=before, rounded=rounded, after=after, change=upper(max(before, rounded, after)))


def measure(o, sources, previous, tables):
    """Recover R377 for this rim, then add the residual refinement and origin changes."""
    origins, details = {}, {}
    prior = [r for r in previous['uncertainty'] if r['side'] == o.side]
    require(tuple(r['origin'] for r in prior) == ORIGINS and
            all(float(r['floor']) == FLOOR for r in prior), 'missing rate floor')
    old_error, = {float(r['total']) for r in prior}
    require(old_error >= FLOOR, 'prior sensitivity')
    for origin in ORIGINS:
        meta = dict(**o.meta(), origin=origin, index=FULL)
        settings = {r['setting']: r for r in previous['refinements']
                    if r['origin'] == origin and r['side'] == o.side}
        changes = {}
        for name, patch, curve, count, alternate in gap.settings(o, sources, origin):
            data = moments(patch, curve, count, alternate)
            group, old, controls, rows = enclosure(data)
            if name == 'fine':
                origins[origin], baseline = group, old
                fine = data
                earlier = [r for r in previous['controls']
                           if r['side'] == o.side and r['origin'] == origin]
                for actual, stored in zip(controls, earlier, strict=True):
                    require(all(str(v) == stored[k] for k, v in {**meta, **actual}.items()),
                            'different R377 contraction')
                tables['remainder'].extend(dict(**meta, **r) for r in rows)
            if alternate:
                within([fine.means-data.means, fine.rms-data.rms], 1e-9, 'residual projection')
            past = dict(**meta, setting=name, samples=count, order=len(data.rms),
                        degree=data.degree, checks=len(controls),
                        maximum_difference=max(r['discrepancy'] for r in controls),
                        minimum=old[1]['lower'][FULL].min(), maximum=old[1]['upper'][FULL].max(),
                        **rate.change(baseline, old))
            require({k: str(v) for k, v in past.items()} == settings[name], 'R377 refinement '+name)
            delta = change(origins[origin], group)
            changes[name] = delta['change']
            tables['refinements'].append(dict(**meta, setting=name, samples=count,
                order=len(data.rms), degree=data.degree, checks=len(rows), **delta,
                minimum=group[2]['lower'][FULL].min(), maximum=group[2]['upper'][FULL].max(),
                maximum_difference=max(r['discrepancy'] for r in rows),
                center_guard=max(r['center_guard'] for r in rows)))
        require(changes.keys() == settings.keys(), 'refinement inventory')
        last = {k: changes[f'{k}_{v}'] for k, v in MID.items()}
        last['independent'] = changes['independent']
        within(list(last.values()), FLOOR, 'residual refinements')
        details[origin] = dict(**meta, **last, subtotal=cost(*last.values()))
    delta = change(origins['peak'], origins['line'])
    shift = within(delta['change'], FLOOR, 'residual origin')
    error = cost(old_error, max(r['subtotal'] for r in details.values()), shift)
    tables['sensitivity'].extend(dict(**r, previous=old_error, before=delta['before'],
        rounded=delta['rounded'], after=delta['after'], shift=shift, total=error)
        for r in details.values())
    return {key: group[2] for key, group in origins.items()}, error
