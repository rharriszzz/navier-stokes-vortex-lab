"""Transfer the matched full-square endpoint to unknown square widths at 9 mm."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import fsum

from . import ring_grid_check as grid
from .ring_calibration import Interval
from .ring_map_check import saved_interval
from .ring_mixed import FLOOR, H, upper
from .ring_offsets import DIRECTIONS
from .ring_offsets_check import add, fixed
from .ring_phase_chord import interpolate
from .ring_radius import require
from .ring_radius_check import read
from .ring_reconstruct import norms
from .ring_sides import SIDES
from .ring_width_range import interpolation_limit

LABEL = 'gap_high'
FULL = 2  # Last Bernstein control in squared assumed width, i.e. both axes use h.


def selected(path, **keys):
    return [r for r in read(path+'.csv') if r['release'] == LABEL
            and all(r[k] == str(v) for k, v in keys.items())]


def single(path, **keys):
    row, = selected(path, **keys)
    return row


def endpoint(refs):
    """Rebuild R364 index 16 from R353, R363 and the signed phase sectors."""
    ref = refs.exact[LABEL]
    factor = refs.factor
    effect = saved_interval(ref, 'effect')
    base = saved_interval(ref, 'pct')
    scale = grid.PERCENT*factor/effect
    require(factor.sign == 'positive' and effect.sign == scale.sign == 'negative', 'normalization')
    rims = []
    spatial = {}
    for side in SIDES:
        data = single('r363/budgets', side=side, origin='peak', setting='fine')
        charge = upper(float(data['length'])*(1+norms(1.)[0]**2)*float(data['velocity']))
        require(charge == float(data['remainder']) and float(data['mixed']) ==
                upper(float(data['mixed_poly'])+charge), 'spatial remainder')
        spatial[side+'_spatial'] = charge
        values = {}
        for term in ('constant', 'mixed'):
            record = single('r363/uncertainty', side=side, origin='peak', term=term)
            require(float(record['floor']) == FLOOR, 'missing mixed floor')
            v = Interval.around(float(data[term]), float(record['total']))
            require(v == saved_interval(single('r363/rims', side=side), term), 'side interval')
            values[term] = v
        rims.append(values)
    front, back = rims
    constant = grid.PERCENT*(factor*(front['constant']-back['constant']))/effect
    mixed = grid.PERCENT*(factor*add(front['mixed'], back['mixed']))/abs(effect)
    prior = single('r363/comparison')
    for key, v in dict(factor=factor, effect=effect, constant=constant, mixed=mixed).items():
        require(saved_interval(prior, key) == v, 'R363 '+key)

    axes = []
    for axis in DIRECTIONS:
        meta = dict(axis=axis, width_index=16)
        sectors = selected('r364/sectors', **meta)
        require(len(sectors) == 64, 'endpoint sectors')
        uncertainty = selected('r364/uncertainty', axis=axis, origin='peak')
        charges = selected('r364/charges', axis=axis, origin='peak')
        for pair in (uncertainty, charges):
            require(tuple(r['side'] for r in pair) == SIDES, 'endpoint sides')
        require(all(float(r['floor']) == FLOOR for r in uncertainty), 'missing axis floor')
        error, charge = (sum(float(r['total']) for r in pair) for pair in (uncertainty, charges))
        lo = Interval.around(min(float(r['minimum']) for r in sectors), error)
        hi = Interval.around(max(float(r['maximum']) for r in sectors), error)
        parts = dict(low_pct=scale*hi, high_pct=scale*lo, allowance=abs(scale)*fixed(charge))
        limits = single('r364/ranges', **meta)
        for k, v in parts.items():
            require(v == saved_interval(limits, k), 'R364 axis '+k)
        axes.append(parts)
    x, z = axes
    left, right = (add(base, constant, x[k], z[k]) for k in ('low_pct', 'high_pct'))
    allowance = add(x['allowance'], z['allowance'], mixed)
    values = dict(low_knots=left, high_knots=right, allowance=allowance,
                  lower=left-allowance, upper=add(right, allowance))
    row = single('r364/widths', width_index=16)
    for k, v in values.items():
        require(v == saved_interval(row, k), 'changed full-square endpoint '+k)
    return dict(release=LABEL, width_index=16, assumed_mm=H, **spatial,
                **grid.columns(factor=factor, effect=effect, scale=scale, base=base,
                    constant=constant, mixed=mixed, x_charge=x['allowance'],
                    z_charge=z['allowance'], **values))


def full_charge(record):
    """Use the full stencil norm even when the true square is narrower."""
    # R365 rounded upward in several steps. A single rational calculation
    # can fall one ulp below its stored charge. Keep both upper bounds.
    weight = norms(1.)[0]
    require(F(weight) >= F(17, 12), 'stencil norm')
    magnitude = F(float(record['length']))*F(weight)**2
    change = sum(F(float(record[k])) for k in ('refinement', 'primitive', 'projected'))
    numerical = max(record['numerical'], upper(magnitude*change))
    tail = max(record['tail'], upper(magnitude*F(float(record['remainder']))))
    total = upper(F(numerical)+F(tail))
    require(record['allowance'] <= total < FLOOR, 'node charge')
    return dict(full_weight=weight, full_numerical=numerical, full_tail=tail, full_charge=total)


def phase_value(response, phase):
    """Off knots, include the entire chord allowance including seam crossings."""
    v = interpolate(response.values[FULL], phase)
    limit = interpolation_limit(response.limits[FULL], phase)
    return Interval.around(v, upper(response.error[FULL]+limit))


def validation(scale, checks, probes):
    """Charge differences in values separately from the derivative budget."""
    rows = []
    for side in SIDES:
        values = [r for r in probes if r['side'] == side and r['index'] == FULL]
        errors = {k: max(r['net_'+k] for r in values) for k in ('alternate', 'gauss', 'drift')}
        errors['direct'] = max(r['difference'] for r in checks if r['side'] == side)
        rows.append(dict(release=LABEL, side=side, **errors, total=upper(fsum(errors.values()))))
    charge = upper(F(abs(scale).high)*sum(F(r['total']) for r in rows))
    return [dict(**r, additional_pct=charge) for r in rows], Interval.around(0., charge)


@dataclass(frozen=True)
class Transfer:
    """Two signed endpoint limits and two rate limits, including sensitivity."""
    lower: Interval
    upper: Interval
    d: Interval
    e: Interval

    @classmethod
    def from_rows(cls, start, rate, extra):
        require(start['release'] == rate['release'] == LABEL and int(start['width_index']) == 16
                and int(rate['index']) == FULL, 'fixed correction')
        require(extra.value == 0., 'validation must not shift the center')
        a, b = (add(saved_interval(start, k), extra) for k in ('lower', 'upper'))
        d, e = (saved_interval(rate, k) for k in ('lower', 'upper'))
        require(a.value <= b.value and d.value <= e.value, 'reversed limits')
        return cls(a, b, d, e)

    def limits(self, lam):
        require(0 <= lam <= 1, 'squared width ratio')
        if lam == 1:
            return self.lower, self.upper
        # All recorded sites are dyadic. Enclose the complement for general inputs.
        t = 1.-lam
        offset = fixed(t) if F(t) == 1-F(lam) else Interval.around(t, 0.)
        return self.lower-offset*self.e, self.upper-offset*self.d

    def conditions(self):
        """Both quarter tests are affine in t = 1-lambda. Test the two ends exactly."""
        rows = []
        for side, bound, slope, sign in (('lower', self.lower, self.e, 1),
                                         ('upper', self.upper, self.d, -1)):
            for lam in (0, 1):
                t = 1-lam
                m = 1+sign*(F(bound.value)-t*F(slope.value))
                l, u = sorted((1+sign*(F(bound.low)-t*F(slope.high)),
                               1+sign*(F(bound.high)-t*F(slope.low))))
                minus, plus = 4*l-3*m, 5*m-4*u
                rows.append(dict(release=LABEL, side=side, lam=lam, true_mm=lam*H,
                    center=m, low=l, high=u, minus=minus, plus=plus,
                    slack=float(min(minus, plus)), resolved=min(minus, plus) > 0))
        return rows

    def summary(self, observations):
        rows = self.conditions()
        active = min(rows, key=lambda r: min(r['minus'], r['plus']))
        sufficient = all(r['resolved'] for r in rows)
        misses = sum(r['decision'] == 'fail' for r in observations)
        require(not (sufficient and misses), 'sufficient enclosure contradicts measured miss')
        decision = 'sufficient' if sufficient else 'inconclusive'
        p, q = self.limits(0.)
        return dict(release=LABEL, assumed_mm=H, enclosure=decision, measured_misses=misses,
            controls=len(observations), gate=active['side'], gate_true_mm=active['true_mm'],
            slack=active['slack'], low_all=min(p.low, self.lower.low), high_all=max(q.high, self.upper.high),
            **grid.columns(d=self.d, e=self.e, point_lower=p, point_upper=q,
                           square_lower=self.lower, square_upper=self.upper))
