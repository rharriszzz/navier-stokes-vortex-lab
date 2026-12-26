"""R383. Signed changes and strict two-sided decisions for fixed outline offsets."""
from fractions import Fraction as F
from itertools import product

from .ring_direction import down
from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy
from .ring_grid_check import ONE, PERCENT
from .ring_map_check import saved_interval
from .ring_mixed import upper
from .ring_outline_geometry import ZERO, labels
from .ring_outline_measure import PRIMARY
from .ring_radius import require
from .ring_sides import SIDES
from .ring_velocity_margins import Margin, margins, outward


def classify(m: Margin):
    """Resolve either sign only at more than four times *both* deviations."""
    require(m.low <= m.center <= m.high, 'invalid limits')
    reverse = Margin(-m.center, -m.high, -m.low)
    if min(m.tests) > 0:
        return 'pass'
    return 'fail' if min(reverse.tests) > 0 else 'unresolved'


def strict(original, change, cost):
    """Move the two central margins in opposite directions. Widen both."""
    require(cost >= 0, 'negative sensitivity')
    result = {}
    for name, m in margins(original).items():
        delta = change if name == 'lower' else -change
        after = Margin(m.center+delta, m.low+delta-cost, m.high+delta+cost)
        require(after.tests == tuple(v+delta-4*cost for v in m.tests), 'strict margin')
        result[name] = after
    return result


def limits(interval, change, cost):
    """Preserve the stored zero endpoints exactly, round nonzero bounds out."""
    if change == cost == 0:
        return interval.value, interval.low, interval.high
    return (float(F(interval.value)+change), down(F(interval.low)+change-cost),
            upper(F(interval.high)+change+cost))


def normalization(row, scale):
    k, e = (saved_interval(row, x) for x in ('factor', 'effect'))
    require(k.sign == 'positive' and e.sign == 'negative' and PERCENT*k/e == scale,
            'changed calibration')
    central = 100*F(k.value)/F(e.value)
    for a, b in product((k.low, k.high), (e.low, e.high)):
        require(F(scale.low) <= 100*F(a)/F(b) <= F(scale.high), 'normalization corner')
    return k, central


def propagate(scale, nominal, changes, charges, direct):
    """Bound the change, including products of scale and section errors."""
    low, high = F(scale.low), F(scale.high)
    require(low <= nominal <= high and len(changes) == len(charges) == 2, 'invalid scale or sections')
    signal = nominal*(changes[0]-changes[1])
    total = outward(*charges)
    magnitude = sum(map(abs, changes))
    scaled = upper(max(abs(low), abs(high))*F(total))
    normalization_cost = upper(max(nominal-low, high-nominal)*magnitude)
    residual = discrepancy(signal, nominal*direct, AGREE)
    cost = outward(scaled, normalization_cost, residual)
    return signal, F(cost), dict(section_cost=total, scaled_cost=scaled,
                                  scale_cost=normalization_cost, residual=residual, cost=cost)


def decision(row, scale, sample, sections, off, model, tables):
    """Use each observed offset as signed. Do not take a worst sign over offsets."""
    meta = dict(**sample.meta(), **labels(off), model=model)
    factor, s = normalization(row, scale)
    original = saved_interval(row, 'pct')
    estimate = saved_interval(row, 'estimate')
    require(ONE-abs(original) == saved_interval(row, 'margin'), 'original margin')
    fixed = off == ZERO or model == 'shared'
    require(model in ('paired', 'separate', 'shared'), 'unknown cost model')
    baseline = [sections[side][ZERO].net[PRIMARY] for side in SIDES]
    now = [sections[side][ZERO if fixed else off] for side in SIDES]
    changes = [item.net[PRIMARY]-old for item, old in zip(now, baseline, strict=True)]
    direct = F(now[0].common[PRIMARY])-F(now[1].common[PRIMARY])
    charges = [0. if fixed else getattr(item, model+'_cost') for item in now]
    delta, cost, terms = propagate(scale, s, changes, charges, direct)
    change, extra, _ = propagate(factor, F(factor.value), changes, charges, direct)
    if fixed:
        require(delta == cost == change == extra == 0, 'identity disturbed')
    bounds = strict(original, delta, cost)
    for side, m in bounds.items():
        minus, plus = m.tests
        miss_minus, miss_plus = Margin(-m.center, -m.high, -m.low).tests
        tables['conditions'].append(dict(**meta, margin=side, center=m.center,
            low=m.low, high=m.high, minus=minus, plus=plus, miss_minus=miss_minus,
            miss_plus=miss_plus, result=classify(m)))
    states = {classify(m) for m in bounds.values()}
    verdict = 'pass' if states == {'pass'} else 'fail' if 'fail' in states else 'unresolved'
    remaining = min(min(m.tests) for m in bounds.values())
    pct, low, high = limits(original, delta, cost)
    value, low_value, high_value = limits(estimate, change, extra)
    signed = now[0].net[PRIMARY]-now[1].net[PRIMARY]
    require(F(low) <= s*signed-100 <= F(high) and
            F(low_value) <= F(factor.value)*signed <= F(high_value), 'weighted estimate')
    discrepancy(F(original.value)+delta, s*signed-100, AGREE)
    sign = 'zero' if fixed else classify(Margin(delta, delta-cost, delta+cost))
    tables['response'].append(dict(**meta, scale=s, low_scale=scale.low, high_scale=scale.high,
        delta_facing=changes[0], delta_far=changes[1], direct=direct, facing_cost=charges[0],
        far_cost=charges[1], **terms, delta_pct=delta, delta_estimate=change,
        estimate_cost=float(extra)))
    tables['summary'].append(dict(**meta, assumed_mm=row['assumed_mm'], baseline=original.value,
        facing=float(now[0].net[PRIMARY]), far=float(now[1].net[PRIMARY]), contrast=float(signed),
        delta_facing=float(changes[0]), delta_far=float(changes[1]),
        delta_contrast=float(changes[0]-changes[1]), estimate=value, low_estimate=low_value,
        high_estimate=high_value, delta_pct=float(delta), low_delta=down(delta-cost),
        high_delta=upper(delta+cost), change_sign={'pass': 'positive', 'fail': 'negative'}.get(sign, sign),
        pct=pct, low_pct=low, high_pct=high, strict_remaining=down(remaining), decision=verdict))
    return verdict
