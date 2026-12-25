"""Strict 1% tests for bounded errors on a fixed velocity grid, in mm/s."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil, inf, nextafter

from .ring_calibration import Interval
from .ring_grid_check import ONE
from .ring_map_check import saved_interval
from .ring_mixed import upper
from .ring_radius import require

TICKS = 100_000_000  # Report inclusive allowances in steps of 0.01 nm/s.


def distance(a, b) -> float:
    """Round the l1 distance of two complete coefficient vectors upward."""
    require(a.shape == b.shape, 'weight layout')
    return upper(sum(abs(F(x)-F(y)) for x, y in zip(a.flat, b.flat, strict=True)))


def outward(*terms) -> float:
    require(all(x >= 0 for x in terms), 'negative cost')
    return upper(sum(map(F, terms)))


@dataclass(frozen=True)
class Gain:
    """Central response and a bound on the change in the scaled vector."""
    value: F
    error: float

    @property
    def strict(self) -> F:
        return self.value+4*F(self.error)


def gain(norm: F, cost: float, scale: Interval) -> tuple[Gain, dict]:
    require(norm > 0 and cost >= 0 and scale.sign == 'negative', 'gain inputs')
    s = abs(scale)
    weight = upper(F(s.high)*F(cost))
    scaling = upper(norm*max(F(s.value)-F(s.low), F(s.high)-F(s.value)))
    g = Gain(norm*F(s.value), outward(weight, scaling))
    require(g.value > 4*F(g.error), 'unresolved gain')
    record = dict(norm_mm=float(norm), norm_upper_mm=upper(norm), weight_error_mm=cost,
                  scale=scale.value, low_scale=scale.low, high_scale=scale.high,
                  weight_cost=weight, scale_cost=scaling, gain=float(g.value),
                  gain_error=g.error, gain_upper=upper(g.value+F(g.error)),
                  strict_cost=upper(g.strict))
    return g, record


@dataclass(frozen=True)
class Margin:
    """The signed distance from one limit, with its original numerical charges."""
    center: F
    low: F
    high: F

    @property
    def tests(self) -> tuple[F, F]:
        return 4*self.low-3*self.center, 5*self.center-4*self.high

    def reduced(self, g: Gain, b: F) -> 'Margin':
        require(b >= 0, 'negative velocity allowance')
        loss, error = g.value*b, F(g.error)*b
        return Margin(self.center-loss, self.low-loss-error, self.high-loss+error)


def margins(p: Interval) -> dict:
    # Keep the outward rounding of the archived 1−|P| on the nearer side.
    opposite = Interval(-p.value, -p.high, -p.low)
    result = {}
    for name, signed in [('lower', opposite), ('upper', p)]:
        limits = ONE-signed
        result[name] = Margin(1-F(signed.value), F(limits.low), F(limits.high))
    return result


def allowance(sides: dict, g: Gain) -> tuple[F, int | None]:
    """The threshold is open. Exact equality, even on the reporting grid, fails."""
    require(g.strict > 0, 'zero gain')
    limit = min(min(m.tests) for m in sides.values())/g.strict
    if limit <= 0:
        return limit, None
    ticks = ceil(limit*TICKS)-1
    require(F(ticks, TICKS) < limit <= F(ticks+1, TICKS), 'rounding')
    return limit, ticks


def decide(row: dict, g: Gain, tables: dict) -> None:
    p = saved_interval(row, 'pct')
    archived = saved_interval(row, 'margin')
    require(ONE-abs(p) == archived, 'lost direct sensitivity')
    sides = margins(p)
    limit, ticks = allowance(sides, g)
    b = F(ticks or 0, TICKS)
    meta = {key: row[key] for key in ('release', 'case', 'width_mm', 'phase_x', 'phase_z')}
    checks = []
    for side, m in sides.items():
        after = m.reduced(g, b)
        minus, plus = after.tests
        require((minus, plus) == tuple(x-g.strict*b for x in m.tests), 'margin identity')
        checks.extend(after.tests)
        tables['conditions'].append(dict(**meta, side=side, center=m.center, low=m.low,
            high=m.high, minus=m.tests[0], plus=m.tests[1], strict_cost=g.strict,
            ticks=ticks, remaining=after.center, remaining_low=after.low,
            remaining_high=after.high, remaining_minus=minus, remaining_plus=plus,
            resolved=min(minus, plus) > 0))
    require((min(checks) > 0) == (ticks is not None), 'strict decision')
    limiting = min(sides, key=lambda side: min(sides[side].tests))
    m = sides[limiting]
    tables['summary'].append(dict(**meta, assumed_mm=row['assumed_mm'],
        pct=p.value, low_pct=p.low, high_pct=p.high, decision=row['decision'],
        limiting=limiting, margin=float(m.center),
        sensitivity=upper(max(m.center-m.low, m.high-m.center)),
        strict_room=nextafter(float(min(m.tests)), -inf), open_limit_mm_s=limit,
        sufficient_mm_s=None if ticks is None else f'{ticks/TICKS:.8f}',
        deterministic=upper(g.value*b), added_sensitivity=upper(F(g.error)*b),
        strict_remaining=nextafter(float(min(checks)), -inf),
        outcome='sufficient' if ticks else 'unresolved'))
