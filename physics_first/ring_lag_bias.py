"""R437. One correction for a sequence of zero readings, or one per reading.

The raw positions, directions and phase scale stay fixed. R denotes β.
Once the step variables have been eliminated Y is free for the common
correction U and X for the second position W of a transition.
"""
from dataclasses import dataclass, field
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product
from typing import NamedTuple

from . import ring_lag_readings_bounds as bounds
from . import ring_lag_sequence_constraints as sequence
from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import ZERO, Box
from .ring_lag_mismatch import distance, given
from .ring_lag_readings import W, _first, _path, _rename
from .ring_lag_report import Interval, Ranges, contains, intersect, merge
from .ring_lag_sequence import SQUARE
from .ring_lag_zero import Assignment, Pair, _assign, _origin, _pair
from .ring_lag_zero_constraints import (
    M, P, R, Y as U, Z, Row, Rows, axis, collect, drop, extent, fixed,
    point, restrict, sample, section, simplify,
)


class Witness(NamedTuple):
    m: F
    p: F
    correction: F | None              # shared u. None in the separate control
    steps: tuple[Assignment, ...]
    corrections: tuple[F | None, ...]  # None at every missing reading


class Requirements(NamedTuple):
    """Costs of a particular path on the reading scale alone, in µm."""
    spread: F
    separate: F
    shared: F | None  # None if the spread precludes every common correction


def _value(value, maximum, name):
    if type(value) not in (int, F) or not 0 <= value <= maximum:
        raise ValueError(f'expected exact {name} in [0,2ρ] µm')
    return F(value)


def _position(pair, k, r, c, e, separate):
    domain = (Row(Z, 0, r), Row(-Z, 0, r))
    if c is not None:
        domain += (Row(Z, -R if separate else -U, c+e),
                   Row(-Z, -R if separate else U, e-c))
    return tuple(rows for q in _pair(pair, k) if (rows := collect(q, domain)) is not None)


def _two(model, index):
    """Restore both adjacent zeros BEFORE eliminating the common correction."""
    a, b = model.options[index-1:index+1]
    for q, x, y in product(model.joint, a, map(_rename, b)):
        if (both := collect(q, x, y)) is not None:
            yield both


@lru_cache(maxsize=512)
def _transitions(model):
    result = []
    for i in range(1, len(model.pairs)):
        rows = simplify((drop(drop(drop(q, M), P), U) for q in _two(model, i)), R)
        result.append(tuple(bounds.projected(q, i) for q in rows))
    return tuple(result)


@lru_cache(maxsize=512)
def _limits(model):
    if len(model.pairs) < 2:
        start = model.first()
        return (bounds.Limit(0, 0, start, (bounds.Line(ZERO),)),) if start else ()
    return tuple(side for group in _transitions(model) for pair in group for side in pair)


@lru_cache(maxsize=8192)
def _slice(model, b, box):
    return simplify((restrict(rows, box) for q in model.joint
                     if (rows := section(q, R, b)) is not None), M)


def _positions(regions, options, b):
    if not regions:
        return None
    out = []
    for group in options:
        spans = (extent(collect(q, section(obs, R, b)), Z) for q, obs in product(regions, group))
        out.append(merge(s for s in spans if s))
    if not all(out):
        raise ArithmeticError('lost a position in a feasible calibration')
    return tuple(out)


@lru_cache(maxsize=8192)
def _sections(model, b, box):
    return _positions(_slice(model, b, box), model.options, b)


@lru_cache(maxsize=1024)
def _small(model, b):
    """R435's recurrence at fixed β, retaining U in the entire prefix."""
    domain = restrict((), model.box)
    if not model.separate:
        domain = collect(domain, axis(U, Interval(-b, b, True, True)))
    states = (sequence.lift(domain),)
    for i, group in enumerate(model.options):
        if i:
            states = tuple(sequence.advance(q) for q in states)
        options = [sequence.lift(v) for q in group if (v := section(q, R, b)) is not None]
        states = sequence.live((sequence.combine(a, q) for a, q in product(states, options)),
                               model.maximum)
        if not states:
            break
    return sequence.live((sequence.eliminate(q, Z) for q in states), model.maximum)


def _capped(model, b, cap):
    return simplify((sequence.substitute(q, cap) for q in _small(model, b)), M)


def _choose(rows, m, p):
    return sample(extent(collect(rows, fixed(M, m), fixed(P, p)), U))


@dataclass(frozen=True)
class Calibration:
    pairs: tuple[Pair, ...]
    kappa: F
    rho: F
    readings: tuple[F | None, ...]
    epsilon: F
    separate: bool
    box: Box
    # Deterministic from the above parameters. Avoid hashing all the constraints.
    options: tuple[tuple[Rows, ...], ...] = field(hash=False)  # local m,p,z,(u or β)
    joint: tuple[Rows, ...] = field(hash=False)                # m,p,(u),β
    regions: tuple[Rows, ...] = field(hash=False)              # m,p,β

    @property
    def maximum(self):
        return 2*self.rho

    def bound(self, value) -> F:
        return _value(value, self.maximum, 'correction bound β')

    def first(self, box: Box = SQUARE) -> Onset | None:
        return _first(self.regions, box)

    def at(self, beta) -> tuple[Rows, ...]:
        b = self.bound(beta)
        return simplify((section(q, R, b) for q in self.regions), M)

    def offsets(self, beta, box: Box = SQUARE) -> Ranges:
        """All common corrections at these bands. Empty iff infeasible."""
        if self.separate:
            raise ValueError('no common correction in the separate control')
        return merge(extent(q, U) for q in _slice(self, self.bound(beta), box))

    def sections(self, beta, box: Box = SQUARE) -> tuple[Ranges, ...] | None:
        """Marginals over whole histories. Not a Cartesian product."""
        return _sections(self, self.bound(beta), box)

    def changes(self, beta) -> tuple[Ranges, ...] | None:
        """Every reachable signed change at each transition, including holes."""
        b = self.bound(beta)
        if not self.at(b):
            return None
        result = []
        for group in _transitions(self):
            spans = []
            for left, right in group:
                if left.start.admits(b):
                    x, y = left.active(b), right.active(b)
                    spans.append(Interval(-x.at(b), y.at(b), not x.strict, not y.strict))
            if not spans:
                raise ArithmeticError('lost a transition at a feasible setting')
            result.append(merge(spans))
        return tuple(result)

    @property
    def limits(self):
        return _limits(self)

    def upper(self, beta) -> bounds.Peak | None:
        """Supremum over all histories, including a flag for attainment."""
        return bounds.peak(self.limits, self.bound(beta))

    def lower(self, beta) -> Onset | None:
        """First possible change cap at this β. May be unattained."""
        starts = (sequence.onset(sequence.eliminate(q, U), self.maximum)
                  for q in _small(self, self.bound(beta)))
        return min(starts, key=lambda t: (t.radius, not t.attained), default=None)

    def _path(self, zeros):
        path = tuple(zeros)
        if len(path) != len(self.pairs) or any(
                type(z) not in (F, int) or abs(z) > self.rho for z in path):
            raise ValueError('expected one exact zero in [−ρ,ρ] per check')
        return tuple(map(F, path))

    def _errors(self, path):
        return tuple(z-c for z, c in zip(path, self.readings, strict=True) if c is not None)

    def requirements(self, zeros) -> Requirements:
        """Smallest β for these zeros on the reading scale. Does not test the steps."""
        a = self._errors(self._path(zeros))
        spread = max(a, default=ZERO)-min(a, default=ZERO)
        need = max(ZERO, max(map(abs, a), default=ZERO)-self.epsilon)
        return Requirements(spread, need, need if spread <= 2*self.epsilon else None)

    def realize(self, m, p, beta, *, zeros=None, cap=None, correction=None) -> Witness:
        """Construct or check a path. Select u before choosing individual zeros."""
        box = given((m, p))
        m, p, b = F(m), F(p), self.bound(beta)
        if cap is not None:
            cap = _value(cap, self.maximum, 'change cap')
        if correction is not None and (self.separate or type(correction) not in (int, F)
                                       or abs(correction) > b):
            raise ValueError('expected one exact common correction in [−β,β]')
        path = None if zeros is None else self._path(zeros)
        if cap is not None and path is None:
            rows = simplify((restrict(q, box) for q in _capped(self, b, cap)), M)
        else:
            rows = _slice(self, b, box)
        if not rows:
            raise ValueError('infeasible band, change cap or zero readings')
        u = None
        if not self.separate:
            allowed = merge(extent(q, U) for q in rows)
            if path is not None:
                a = self._errors(path)
                if a:
                    lo, hi = max(a)-self.epsilon, min(a)+self.epsilon
                    allowed = merge(t for s in allowed if (t := _clip(s, lo, hi)))
            if not allowed or (correction is not None and
                               not any(contains(s, correction) for s in allowed)):
                raise ValueError('no such common correction for this path')
            u = _origin(allowed) if correction is None else F(correction)
            rows = simplify((collect(q, fixed(U, u)) for q in rows), M)
        ranges = _positions(rows, self.options, b)
        if path is None:
            path = _path(ranges, cap)
        elif not all(any(contains(t, z) for t in spans)
                     for z, spans in zip(path, ranges, strict=True)):
            raise ValueError('inconsistent zero position or reading')
        if cap is not None and any(abs(x-y) > cap for x, y in pairwise(path)):
            raise ValueError('exceeded the proposed change cap')
        steps = tuple(_assign(s, m, p, z, self.kappa) for s, z in zip(self.pairs, path, strict=True))
        corrections = []
        for z, c in zip(path, self.readings, strict=True):
            v = None
            if c is not None:
                v = max(-b, min(b, z-c)) if self.separate else u
                if abs(z-c-v) > self.epsilon:
                    raise ArithmeticError('correction failed the original reading')
            corrections.append(v)
        return Witness(m, p, u, steps, tuple(corrections))

    def fit(self, beta, cap) -> Witness | None:
        """One actual fit under the optional change cap, if possible."""
        b, d = self.bound(beta), _value(cap, self.maximum, 'change cap')
        rows = _capped(self, b, d)
        return self.realize(*point(rows[0]), b, cap=d) if rows else None

    def extreme(self, beta, *, tolerance=F(1, 10**6)) -> Witness | None:
        """Attain the sharp limit or come strictly within the positive tolerance."""
        b = self.bound(beta)
        if type(tolerance) not in (int, F) or tolerance <= 0:
            raise ValueError('expected a positive exact tolerance in µm')
        best = self.upper(b)
        if best is None:
            return None
        value, closed, i, sign = best
        if not i:
            return self.realize(*point(self.at(b)[0]), b)
        test = (Row(sign*Z, -sign*W, -value if closed else tolerance-value, not closed),)
        for q in _two(self, i):
            rows = collect(section(q, R, b), test)
            if extent(rows, M) is None:
                continue
            m, p = point(rows)
            u = None if self.separate else _choose(rows, m, p)
            pair = collect(rows, fixed(M, m), fixed(P, p), () if u is None else fixed(U, u))
            z = sample(extent(pair, Z))
            w = sample(extent(section(pair, Z, z), W))
            other = self.realize(m, p, b, correction=u)
            path = [s.z for s in other.steps]
            path[i-1:i+1] = z, w
            return self.realize(m, p, b, zeros=path, correction=u)
        raise ArithmeticError('missing witness for the sharp bound')


def _clip(span, lo, hi):
    return intersect(span, Interval(lo, hi, True, True)) if lo <= hi else None


def calibrate(pairs, kappa, rho, readings=None, epsilon=0, *, edges=None,
              separate=False) -> Calibration:
    """Fit one band with a fixed independent allowance ε₀. Vary only β."""
    pairs = tuple(pairs)
    if any(not isinstance(s, Pair) for s in pairs):
        raise ValueError('expected calibration pairs with raw positions')
    if type(separate) is not bool:
        raise ValueError('expected a boolean for separate corrections')
    k, r, box = distance(kappa), distance(rho, 'zero radius'), given(edges)
    e = _value(epsilon, 2*r, 'individual allowance ε₀')
    values = (None,)*len(pairs) if readings is None else tuple(readings)
    if len(values) != len(pairs) or any(v is not None and
            (type(v) not in (F, int) or abs(v) > r) for v in values):
        raise ValueError('supply one reading in [−ρ,ρ] or None per check')
    values = tuple(None if v is None else F(v) for v in values)
    options = tuple(_position(s, k, r, c, e, separate)
                    for s, c in zip(pairs, values, strict=True))
    domain = axis(R, Interval(ZERO, 2*r, True, True))
    if not separate:
        domain += (Row(-U, -R, ZERO), Row(U, -R, ZERO))
    joint = (restrict(domain, box),)
    for group in options:
        joint = simplify((collect(q, drop(obs, Z)) for q, obs in product(joint, group)), R)
        if not joint:
            break
    regions = joint if separate else simplify((drop(q, U) for q in joint), R)
    return Calibration(pairs, k, r, values, e, separate, box, options, joint, regions)
