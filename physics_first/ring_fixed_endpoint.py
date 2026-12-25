"""Recover the signed full-square controls for the seven 8 mm releases.

R364 and R366 used a matched inverse. Only their last width control also
uses the required fixed inverse. All fluxes and costs below are in mm²/s
until multiplication by the signed or absolute percentage scale.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

import numpy as np

from . import ring_grid_check as grid
from .ring_average import HALF
from .ring_calibration import Interval
from .ring_far import ORIGINS
from .ring_gap_point import cost
from .ring_map_check import saved_interval
from .ring_mean_range import CHARGES
from .ring_mixed import FLOOR, H, ORDER, upper, velocity_remainder
from .ring_offsets import DIRECTIONS, PHASES
from .ring_offsets_check import add, fixed
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_reconstruct import norms
from .ring_sides import SIDES
from .ring_transfer import CHANGES

LABELS = ('nominal', *CHANGES)
INDEX = 16
WEIGHT = norms(1.)[0]


@lru_cache(40)
def archive(path):
    return read(path+'.csv')


def rows(path, label, **keys):
    return [r for r in archive(path) if r['release'] == label
            and all(r[k] == str(v) for k, v in keys.items())]


def one(path, label, **keys):
    row, = rows(path, label, **keys)
    return row


def verify(row, **fields):
    for key, value in fields.items():
        require(saved_interval(row, key) == value, 'changed '+row['release']+' '+key)


def sensitivity(records):
    """Recover the saved sum and any shortfall against the exact component total."""
    require(tuple(r['origin'] for r in records) == ORIGINS, 'sensitivity origins')
    totals = []
    for r in records:
        keys = list(r)
        fields = keys[keys.index('floor'):keys.index('subtotal')]
        values = [float(r[k]) for k in fields]
        # Recover the saved reduction, then protect the exact sum too.
        require(values[0] == FLOOR and min(values) >= 0, 'sensitivity floor')
        subtotal = float(r['subtotal'])
        require(subtotal == sum(values), 'stored subtotal')
        totals.append(max(F(subtotal), sum(map(F, values))))
    a, b = records
    shift = float(a['shift'])
    value = float(a['total'])
    require(shift >= 0 and b['shift'] == a['shift'] and b['total'] == a['total']
            and value == max(float(x['subtotal']) for x in records)+shift, 'origin sensitivity')
    return value, max(F(0), max(totals)+F(shift)-F(value))


def joint(refs, label, side, audit):
    """Rebuild the signed constant and mixed bound, charging the spatial tail once."""
    path = 'r363/' if label == 'nominal' else 'r366/joint_'
    data = one(path+'budgets', label, side=side, origin='peak', setting='fine')
    terms = rows(path+'terms', label, side=side)
    order = range(4, ORDER)
    require([(int(r['x_mode']), int(r['z_mode'])) for r in terms] ==
            list(product(order, repeat=2)), 'joint mode pairs')
    length, velocity, spatial = (float(data[k]) for k in ('length', 'velocity', 'remainder'))
    require(HALF == 3.25 and F(WEIGHT) >= F(17, 12) and
            velocity == velocity_remainder(ORDER, refs.cases[label], HALF) and
            spatial == upper(length*(1+WEIGHT**2)*velocity), 'patch or inverse norm')
    tail = max(F(spatial), F(length)*(1+F(WEIGHT)**2)*F(velocity))
    values = {}
    for term in ('constant', 'mixed'):
        components = np.array([float(r[term]) for r in terms])
        total = float(data[term])
        exact = sum(map(F, components))
        if term == 'constant':
            require(components.sum() == total, 'signed constant')
            rounding = abs(exact-F(total))
        else:
            poly = float(data['mixed_poly'])
            require(min(components) >= 0 and components.sum() == poly
                    and upper(poly+spatial) == total, 'mixed polynomial')
            rounding = max(F(0), max(F(poly), exact)+tail-F(total))
        uncertainty, shortfall = sensitivity(rows(path+'uncertainty', label, side=side, term=term))
        values[term] = Interval.around(total, uncertainty)
        audit.append(dict(release=label, side=side, term=term, components=len(components),
            value=total, spatial=spatial if term == 'mixed' else 0., sensitivity=uncertainty,
            sum_guard=upper(rounding), sensitivity_guard=upper(shortfall),
            extra=upper(rounding+shortfall)))
    verify(one(path+'rims', label, side=side), **values)
    return values, spatial


def axis_limits(label, axis, scale, audit):
    """Use shared-phase sector extrema, reversing their order for negative E."""
    path = 'r364/' if label == 'nominal' else 'r366/axis_'
    keys = dict(axis=axis, width_index=INDEX)
    sectors = rows(path+'sectors', label, **keys)
    size = PHASES//64
    require(len(sectors) == 64, 'sector count')
    for i, r in enumerate(sectors):
        require(int(r['count']) == size and float(r['start']) == i/64
                and all(i*size <= int(r[k]) < (i+1)*size for k in ('argmin', 'argmax'))
                and float(r['minimum']) <= float(r['first']) <= float(r['maximum']),
                'sector coverage')
    errors, charges = [], []
    for side in SIDES:
        error, shortfall = sensitivity(rows(path+'uncertainty', label, side=side, axis=axis))
        r = one(path+'charges', label, side=side, axis=axis, origin='peak')
        parts = [float(r[k]) for k in CHARGES]
        charge = float(r['total'])
        require(min(parts) >= 0 and upper(parts[0]+parts[1]+parts[2]) == charge,
                'angular, assignment and between-knot terms')
        rounding = max(F(0), sum(map(F, parts))-F(charge))
        audit.append(dict(release=label, side=side, term=axis, components=len(parts),
            value=charge, spatial=0., sensitivity=error, sum_guard=upper(rounding),
            sensitivity_guard=upper(shortfall), extra=upper(rounding+shortfall)))
        errors.append(error)
        charges.append(charge)
    error, charge = sum(errors), sum(charges)
    lo = Interval.around(min(float(r['minimum']) for r in sectors), error)
    hi = Interval.around(max(float(r['maximum']) for r in sectors), error)
    result = dict(low_pct=scale*hi, high_pct=scale*lo, allowance=abs(scale)*fixed(charge))
    saved = one(path+'ranges', label, **keys)
    require(float(saved['uncertainty']) == error and float(saved['charge']) == charge, 'axis sums')
    verify(saved, minimum=lo, maximum=hi, **result)
    extra = sum(max(F(0), sum(map(F, parts))-F(sum(parts))) for parts in (errors, charges))
    return result, extra


def endpoint(refs, label, audit):
    require(label in LABELS and H == .5, 'expected an 8 mm release')
    factor, ref = refs.factor, refs.exact[label]
    base, effect = (saved_interval(ref, k) for k in ('pct', 'effect'))
    scale = grid.PERCENT*factor/effect
    require(factor.sign == 'positive' and scale.sign == effect.sign == 'negative', 'scale')
    records = []
    (f, fs), (b, bs) = [joint(refs, label, s, records) for s in SIDES]
    constant = grid.PERCENT*(factor*(f['constant']-b['constant']))/effect
    mixed = grid.PERCENT*(factor*add(f['mixed'], b['mixed']))/abs(effect)
    nominal = label == 'nominal'
    previous = one('r363/comparison' if nominal else 'r366/limits', label)
    verify(previous, factor=factor, effect=effect, constant=constant, mixed=mixed)
    (x, xr), (z, zr) = [axis_limits(label, d, scale, records) for d in DIRECTIONS]
    left, right = [add(base, constant, x[k], z[k]) for k in ('low_pct', 'high_pct')]
    allowance = add(x['allowance'], z['allowance'], mixed)
    values = dict(low_knots=left, high_knots=right, allowance=allowance,
                  lower=left-allowance, upper=add(right, allowance))
    path = 'r364/widths' if nominal else 'r366/axis_widths'
    verify(one(path, label, width_index=INDEX), **values)
    # The preceding interval operations already round each end outward.
    # Also protect any earlier scalar sums that preceded interval construction.
    extra = cost(xr, zr, *(r['extra'] for r in records))
    guard = upper(F(abs(scale).high)*F(extra))
    within(guard, FLOOR*abs(scale).high, 'endpoint arithmetic')
    audit.extend(records)
    return dict(release=label, source=path, width_index=INDEX, assumed_mm=H,
                facing_spatial=fs, far_spatial=bs, axis_pair_guard=upper(xr+zr),
                rounding_pct=guard, **grid.columns(factor=factor, effect=effect, scale=scale,
                    base=base, constant=constant, mixed=mixed, x_charge=x['allowance'],
                    z_charge=z['allowance'], **values))
