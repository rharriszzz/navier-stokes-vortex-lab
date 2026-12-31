"""R436. Independent readings of a physical zero, at specified checks.

Use R434's signed two-term inequalities with R now denoting ε, the
common error allowance. Never move the direction or phase reference.
An unmeasured occurrence retains the full radius, not a zero reading.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product

from . import ring_lag_readings_bounds as bounds
from . import ring_lag_sequence_constraints as sequence
from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import ZERO, Box
from .ring_lag_mismatch import distance, given
from .ring_lag_report import Interval, Ranges, contains, merge
from .ring_lag_sequence import SQUARE, _meet
from .ring_lag_zero import Pair, Witness, _assign, _origin, _pair
from .ring_lag_zero_constraints import (
    M, P, R, Z, Row, Rows, axis, collect, drop, extent, point, restrict, sample, section, simplify,
)

W = bounds.W


def _position(pair, k, r, reading):
    domain = (Row(Z, 0, r), Row(-Z, 0, r))
    if reading is not None:
        domain += (Row(Z, -R, reading), Row(-Z, -R, -reading))
    return tuple(rows for q in _pair(pair, k) if (rows := collect(q, domain)) is not None)


def _rename(rows):
    def second(i):
        return i if abs(i) != Z else W if i > 0 else -W
    return tuple(Row(second(i), second(j), c, s) for i, j, c, s in rows)


def _first(regions, box):
    spans = (extent(restrict(q, box), R) for q in regions)
    cut = min(((s.lo, not s.left) for s in spans if s), default=None)
    return Onset(cut[0], not cut[1]) if cut else None


def _two(model, index):
    """Restore both adjacent positions in the same whole-history region."""
    a, b = model.options[index-1:index+1]
    for q, x, y in product(model.regions, a, map(_rename, b)):
        if (both := collect(q, x, y)) is not None:
            yield both


@lru_cache(maxsize=512)
def _transitions(model):
    """The signed changes are projections. Each may use a different witness."""
    result = []
    for i in range(1, len(model.pairs)):
        projections = simplify((drop(drop(q, M), P) for q in _two(model, i)), R)
        result.append(tuple(bounds.projected(q, i) for q in projections))
    return tuple(result)


@lru_cache(maxsize=512)
def _limits(model):
    if len(model.pairs) < 2:
        start = model.first()
        return (bounds.Limit(0, 0, start, (bounds.Line(ZERO),)),) if start else ()
    return tuple(side for group in _transitions(model) for pair in group for side in pair)


@lru_cache(maxsize=8192)
def _positions(model, e, box):
    bands = simplify((restrict(q, box) for q in model.at(e)), M)
    if not bands:
        return None
    result = []
    for options in model.options:
        spans = (extent(collect(q, section(obs, R, e)), Z) for q, obs in product(bands, options))
        result.append(merge(s for s in spans if s))
    if not all(result):
        raise ArithmeticError('lost a position at a feasible setting')
    return tuple(result)


@lru_cache(maxsize=1024)
def _small(model, e):
    """First *possible* change cap at a specified ε, using R435's recurrence."""
    states = (sequence.lift(restrict((), model.box)),)
    for i, group in enumerate(model.options):
        if i:
            states = tuple(sequence.advance(q) for q in states)
        options = [sequence.lift(v) for q in group if (v := section(q, R, e)) is not None]
        states = sequence.live((sequence.combine(a, b) for a, b in product(states, options)),
                               model.maximum)
        if not states:
            break
    return sequence.live((sequence.eliminate(q, Z) for q in states), model.maximum)


@dataclass(frozen=True)
class Calibration:
    pairs: tuple[Pair, ...]
    kappa: F
    rho: F
    readings: tuple[F | None, ...]
    box: Box
    options: tuple[tuple[Rows, ...], ...]  # one group per check, in m,p,z,ε
    regions: tuple[Rows, ...]              # whole history, in m,p,ε

    @property
    def maximum(self):
        return 2*self.rho

    def error(self, value) -> F:
        if type(value) not in (int, F) or not 0 <= value <= self.maximum:
            raise ValueError('expected exact zero reading error ε in [0,2ρ] µm')
        return F(value)

    def first(self, box: Box = SQUARE) -> Onset | None:
        return _first(self.regions, box)

    def at(self, error) -> tuple[Rows, ...]:
        e = self.error(error)
        return simplify((section(q, R, e) for q in self.regions), M)

    def sections(self, error, box: Box = SQUARE) -> tuple[Ranges, ...] | None:
        """Exact individual positions consistent with the entire calibration."""
        return _positions(self, self.error(error), box)

    def changes(self, error) -> tuple[Ranges, ...] | None:
        """Individual signed changes zᵢ₊₁−zᵢ. Gaps and singletons are retained."""
        e = self.error(error)
        if not self.at(e):
            return None
        result = []
        for group in _transitions(self):
            spans = []
            for left, right in group:
                if left.start.admits(e):
                    a, b = left.active(e), right.active(e)
                    spans.append(Interval(-a.at(e), b.at(e), not a.strict, not b.strict))
            if not spans:
                raise ArithmeticError('lost a transition at a feasible setting')
            result.append(merge(spans))
        return tuple(result)

    @property
    def limits(self):
        return _limits(self)

    @property
    def independent(self):
        """Raw reading intervals alone, even when the full history is impossible."""
        return bounds.intervals(self.readings, self.rho)

    def upper(self, error) -> bounds.Peak | None:
        return bounds.peak(self.limits, self.error(error))

    def lower(self, error) -> Onset | None:
        """Infimum over sequences of the largest change. May be unattained."""
        starts = (sequence.onset(q, self.maximum) for q in _small(self, self.error(error)))
        return min(starts, key=lambda t: (t.radius, not t.attained), default=None)

    def realize(self, m, p, error, *, zeros=None, cap=None) -> Witness:
        """Construct a full sequence, or validate every supplied coordinate.

        An optional cap tests existence of a small-change fit at this band.
        It is not imposed in the main calibration.
        """
        box = given((m, p))
        m, p, e = F(m), F(p), self.error(error)
        if cap is not None and (type(cap) not in (F, int) or not 0 <= cap <= self.maximum):
            raise ValueError('expected exact change cap in [0,2ρ] µm')
        allowed = self.sections(e, box)
        if allowed is None:
            raise ValueError('infeasible band or zero readings')
        if zeros is None:
            path = _path(allowed, cap)
        else:
            path = tuple(zeros)
            if len(path) != len(self.pairs) or any(
                    type(z) not in (F, int) or not any(contains(t, z) for t in spans)
                    for z, spans in zip(path, allowed, strict=True)):
                raise ValueError('expected one consistent zero position per check')
            path = tuple(map(F, path))
        if cap is not None and any(abs(x-y) > cap for x, y in pairwise(path)):
            raise ValueError('exceeded the proposed change cap')
        steps = tuple(_assign(s, m, p, z, self.kappa) for s, z in zip(self.pairs, path, strict=True))
        return Witness(m, p, None, steps)

    def fit(self, error, cap) -> Witness | None:
        """Supply one actual fit at this change cap, if there is one."""
        e = self.error(error)
        if type(cap) not in (F, int) or not 0 <= cap <= self.maximum:
            raise ValueError('expected exact change cap in [0,2ρ] µm')
        bands = simplify((sequence.substitute(q, F(cap)) for q in _small(self, e)), M)
        return self.realize(*point(bands[0]), e, cap=cap) if bands else None

    def extreme(self, error, *, tolerance=F(1, 10**6)) -> Witness | None:
        """Attain the sharp bound or come strictly within any positive tolerance."""
        e = self.error(error)
        if type(tolerance) not in (int, F) or tolerance <= 0:
            raise ValueError('expected a positive exact tolerance in µm')
        best = self.upper(e)
        if best is None:
            return None
        value, closed, i, sign = best
        if not i:
            return self.realize(*point(self.at(e)[0]), e)
        lower = value if closed else value-tolerance
        test = (Row(sign*Z, -sign*W, -lower, not closed),)
        for q in _two(self, i):
            rows = collect(section(q, R, e), test)
            if extent(rows, M) is None:
                continue
            m, p = point(rows)
            pair = section(section(rows, M, m), P, p)
            z = sample(extent(pair, Z))
            w = sample(extent(section(pair, Z, z), W))
            path = [_origin(t) for t in self.sections(e, given((m, p)))]
            path[i-1:i+1] = z, w
            return self.realize(m, p, e, zeros=path)
        raise ArithmeticError('missing witness for the sharp bound')


def _path(allowed, cap):
    """At a fixed band the individual sets are independent before imposing a cap."""
    if cap is None:
        return tuple(map(_origin, allowed))
    prefix = []
    for spans in allowed:
        if prefix:
            wide = tuple(Interval(a-cap, b+cap, l, r) for a, b, l, r in prefix[-1])
            spans = _meet(spans, wide)
        if not spans:
            raise ValueError('no fit at this change cap')
        prefix.append(spans)
    path = []
    for spans in reversed(prefix):
        if path:
            spans = _meet(spans, (Interval(path[-1]-cap, path[-1]+cap, True, True),))
        path.append(_origin(spans))
    return tuple(reversed(path))


def calibrate(pairs, kappa, rho, readings=None, *, edges=None) -> Calibration:
    """Fit one band. Preserve every occurrence, including repeated observations."""
    pairs = tuple(pairs)
    if any(not isinstance(s, Pair) for s in pairs):
        raise ValueError('expected calibration pairs with raw positions')
    k, r, box = distance(kappa), distance(rho, 'zero radius'), given(edges)
    values = (None,)*len(pairs) if readings is None else tuple(readings)
    if len(values) != len(pairs) or any(v is not None and
            (type(v) not in (F, int) or abs(v) > r) for v in values):
        raise ValueError('supply one reading in [−ρ,ρ] or None per check')
    values = tuple(None if v is None else F(v) for v in values)
    options = tuple(_position(s, k, r, c) for s, c in zip(pairs, values, strict=True))
    regions = (restrict(axis(R, Interval(ZERO, 2*r, True, True)), box),)
    for group in options:
        # The physical zero is local to a pair. Retain m, p and ε together.
        regions = simplify((collect(q, drop(obs, Z)) for q, obs in product(regions, group)), R)
        if not regions:
            break
    return Calibration(pairs, k, r, values, box, options, regions)
