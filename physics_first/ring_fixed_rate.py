"""R373 signed center and RMS remainder at the fixed full-square inverse.

Keep the historical floating contraction as a cross-check. Independently
contract the stored dyadic matrices with integer arithmetic, including
both directions and the exact product weights at each shared true index.
"""
from fractions import Fraction as F
from math import comb, nextafter, inf

import numpy as np

from . import ring_grid_check as grid, ring_true_width as true
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_fixed_endpoint import rows
from .ring_gap_point import cost
from .ring_gap_remainder import settings
from .ring_gap_width import FULL
from .ring_grid import TAU
from .ring_mean_range_check import minimum
from .ring_mixed import FLOOR, ORDER, upper
from .ring_mixed_check import MID
from .ring_offsets_check import maximum
from .ring_radius import require, within
from .ring_sides import SIDES
from .ring_true_width_check import LEVELS, probe_sites
from .ring_width_bound import moments

TERMS = ('derivative', 'value', 'product')
TURN = F(TAU)
TURN_HIGH = F(upper(TAU))


def integers(matrix):
    """Represent a binary64 matrix by Python integers over one power of two."""
    pairs = [float(x).as_integer_ratio() for x in matrix.flat]
    denominator = max(d for _, d in pairs)
    numbers = [p*(denominator//q) for p, q in pairs]
    return np.array(numbers, dtype=object).reshape(matrix.shape), denominator


def contract(left, matrix, right):
    """Combine coefficients of L_i (C+Cᵀ) R_j at Bernstein index i+j."""
    x, dx = integers(left)
    c, dc = integers(matrix)
    z, dz = integers(right)
    a, b = len(x)-1, len(z)-1
    values = x @ (c+c.T) @ z.T
    totals = [0]*(a+b+1)
    for i, j in np.ndindex(values.shape):
        totals[i+j] += values[i, j]*comb(a, i)*comb(b, j)
    return [F(v, dx*dc*dz*comb(a+b, k)) for k, v in enumerate(totals)]


def enclose(data):
    """Protect the center and each nonnegative term separately at assumed 11."""
    previous = true.control_fields(data)
    old = {k: v[FULL] for k, v in previous.items()}
    a, d = true.catalogue()[:2]
    n = len(data.means)
    va, ra = a.centers[1, :, :n], a.radii[1, :, :n]
    vd, rd = d.centers[1, :, :n], d.radii[1, :, :n]
    center = contract(vd, data.means, va)
    bounds = dict(derivative=contract(rd, data.rms, abs(va)),
                  value=contract(abs(vd), data.rms, ra),
                  product=contract(rd, data.rms, ra))
    records = []
    for i, value in enumerate(center):
        c = float(old['center'][i])
        # Retain the original signed center and cover its complete discrepancy.
        delta = abs(F(c)-TURN*value)+(TURN_HIGH-TURN)*abs(value)
        guard = upper(delta)
        parts = {}
        for k in TERMS:
            exact = TURN_HIGH*bounds[k][i]
            require(exact >= 0 and old[k][i] >= 0, 'negative unsigned contribution')
            parts[k] = max(float(old[k][i]), upper(exact))
        exact_radius = sum(map(F, parts.values()), F(guard))
        radius = max(float(old['radius'][i]), upper(exact_radius))
        lo, hi = nextafter(c-radius, -inf), nextafter(c+radius, inf)
        require(F(radius) >= exact_radius and F(lo) < F(c)-exact_radius
                and F(hi) > F(c)+exact_radius and lo <= old['lower'][i]
                and hi >= old['upper'][i], 'short rate interval')
        diff = max([guard, *(abs(v-old[k][i]) for k, v in parts.items())])
        within(diff, FLOOR, 'independent rate contraction')
        records.append(dict(true_index=i, center=c, **parts, center_guard=guard,
                            radius=radius, lower=lo, upper=hi, discrepancy=diff,
                            original_radius=old['radius'][i]))
    # R373 evaluates three inverse controls together. Only index 2 is used.
    corrected = {k: previous[k].copy() for k in ('lower', 'upper')}
    for k in corrected:
        corrected[k][FULL] = [r[k] for r in records]
    return previous, corrected, records


def change(first, second):
    """Largest endpoint change over both the old and the protected calculation."""
    def distance(a, b):
        return float(max(np.max(abs(a[k][FULL]-b[k][FULL])) for k in ('lower', 'upper')))
    before, after = [distance(a, b) for a, b in zip(first, second, strict=True)]
    return dict(before=before, after=after, change=upper(max(before, after)))


def match_moments(o, fine):
    """The matched endpoint used the high-mode block of these same matrices."""
    path = 'r363/terms' if o.label == 'nominal' else 'r366/joint_terms'
    terms = rows(path, o.label, side=o.side)
    for name, matrix in [('mean', fine.means), ('rms', fine.rms)]:
        require(np.array_equal(matrix[4:, 4:].ravel(), [float(r[name]) for r in terms]),
                'changed endpoint moments '+name)


def measure(o, sources, sites, tables):
    groups, parts = {}, {}
    for origin in ORIGINS:
        meta = dict(**o.meta(), origin=origin, index=FULL)
        changes = {}
        for name, patch, curve, count, alternate in settings(o, sources, origin):
            data = moments(patch, curve, count, alternate)
            old, protected, records = enclose(data)
            if name == 'fine':
                fine = data
                if origin == 'peak':
                    match_moments(o, fine)
                groups[origin] = old, protected
                tables['controls'].extend(dict(**meta, **r) for r in records)
            if alternate:
                within([fine.means-data.means, fine.rms-data.rms], 1e-9, 'independent projection')
            difference = change(groups[origin], (old, protected))
            changes[name] = difference['change']
            tables['refinements'].append(dict(**meta, setting=name, samples=count,
                order=len(data.means), degree=data.degree, checks=len(records),
                maximum_difference=max(r['discrepancy'] for r in records),
                minimum=protected['lower'][FULL].min(), maximum=protected['upper'][FULL].max(),
                **difference))

        raw = dict(probes=[], integrals=[])
        probes, integrals = probe_sites(o, o.curves[origin, 'fine'], origin,
            sources[FINE.source, ORDER], groups[origin][1], raw, sites)
        for name, records in raw.items():
            tables[name].extend(r for r in records if r['index'] == FULL)
        last = {k: changes[f'{k}_{v}'] for k, v in MID.items()}
        last['independent'] = changes['independent']
        within(list(last.values()), FLOOR, 'rate refinements')
        split = dict(zip(('alternate', 'gauss', 'drift'), probes[1, FULL], strict=True))
        items = dict(floor=FLOOR, **last, **split, integral=integrals[FULL])
        parts[origin] = dict(**meta, **items, subtotal=cost(*items.values()))
    shift = change(groups['peak'], groups['line'])['change']
    within(shift, FLOOR, 'rate origin')
    total = cost(max(r['subtotal'] for r in parts.values()), shift)
    tables['uncertainty'].extend(dict(**r, shift=shift, total=total) for r in parts.values())
    return groups['peak'][1], total


def contrast(label, scale, sides, tables):
    """Subtract opposite side limits before taking extrema over true indices."""
    require(scale.sign == 'negative', 'rate scale')
    def limit(side, key, i):
        data, error = sides[side]
        return Interval.around(data[key][FULL, i], error)
    pairs = []
    for i in range(true.RATE+1):
        small = limit('facing', 'lower', i)-limit('far', 'upper', i)
        large = limit('facing', 'upper', i)-limit('far', 'lower', i)
        lo, hi = scale*large, scale*small
        require(lo.value <= hi.value, 'rate order')
        tables['signed'].append(dict(release=label, index=FULL, true_index=i,
            **grid.columns(minimum=small, maximum=large, lower=lo, upper=hi)))
        pairs.append((lo, hi))
    d = minimum([v[0] for v in pairs])
    e = maximum(*(v[1] for v in pairs))
    tables['slopes'].append(dict(release=label, index=FULL, **grid.columns(lower=d, upper=e)))
    return d, e


def check_probes(label, sites, scale, sides, slopes, tables):
    """Cross-check the shared-index signed bounds at both origins."""
    probes = {(r['origin'], r['site'], r['lam'], r['side']): r for r in tables['probes']}
    require(len(probes) == len(sites)*len(ORIGINS)*len(LEVELS)*len(SIDES), 'probe coverage')
    d, e = slopes
    for origin in ORIGINS:
        for site in sites:
            for lam in LEVELS:
                rates = []
                for side in SIDES:
                    r = probes[origin, site, lam, side]
                    require(r['lower'] <= r['rate'] <= r['upper'], 'split rate')
                    rates.append(Interval.around(r['rate'], sides[side][1]))
                signed = scale*(rates[0]-rates[1])
                require(d.low <= signed.low <= signed.high <= e.high, 'direct signed rate')
                tables['checks'].append(dict(release=label, origin=origin, site=site,
                    index=FULL, lam=lam, **grid.columns(facing=rates[0], far=rates[1],
                                                        probe=signed, lower=d, upper=e)))
