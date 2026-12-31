"""R435. One band, a fixed zero radius and a bound per consecutive pair.

All lengths are exact µm on the R434 scales. The movable coordinate
is common to the endpoints of one observation only. It never shifts
the direction reference, phase, grid or target.
"""
from collections import deque
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product

from .ring_lag_edges_inverse import Box, FULL
from .ring_lag_mismatch import distance, given
from .ring_lag_report import Interval, Ranges, contains, intersect, merge
from .ring_lag_sequence_constraints import Part, advance, combine, eliminate, lift, live, substitute
from .ring_lag_zero import Pair, Witness, _assign, _origin, _pair, _zeros
from .ring_lag_zero_constraints import M, P, Z, Row, Rows, axis, extent, collect, restrict, simplify

SQUARE = Box(FULL, FULL)


def _edges(box):
    return tuple(sorted(lift((*axis(M, box.minus), *axis(P, box.plus)))))


def _prefixes(pairs, k, r, box):
    """Each output branch still retains the last zero in the prefix."""
    states = (_edges(box),)
    radius = lift((Row(-Z, 0, r), Row(Z, 0, r)))
    for i, pair in enumerate(pairs):
        if i:
            states = tuple(advance(q) for q in states)
        options = tuple(lift(q) for q in _pair(pair, k))
        states = live((combine(a, b, radius) for a, b in product(states, options)), 2*r)
        yield states
        if not states:
            break


def _meet(a: Ranges, b: Ranges) -> Ranges:
    return merge(t for x, y in product(a, b) if (t := intersect(x, y)))


def _trace(pairs, k, r, m, p, delta):
    """With the edges fixed, propagate *unions* of intervals and backtrack."""
    reach = []
    for pair in pairs:
        allowed = _zeros(_pair(pair, k), m, p, r)
        if reach:
            wide = tuple(Interval(a-delta, b+delta, l, u) for a, b, l, u in reach[-1])
            allowed = _meet(allowed, wide)
        if not allowed:
            raise ValueError('infeasible sequence at these edges and change bound')
        reach.append(allowed)
    path = []
    for spans in reversed(reach):
        if path:
            z = path[-1]
            spans = _meet(spans, (Interval(z-delta, z+delta, True, True),))
        path.append(_origin(spans))
    return tuple(reversed(path))


@dataclass(frozen=True)
class Calibration:
    pairs: tuple[Pair, ...]
    kappa: F
    rho: F
    box: Box
    # One conjunction per alternative in (m,p,Δ). The domains may overlap.
    regions: tuple[Part, ...]

    @property
    def maximum(self) -> F:
        return 2*self.rho

    def change(self, value) -> F:
        if type(value) not in (int, F) or not 0 <= value <= self.maximum:
            raise ValueError('expected exact change bound Δ in [0,2ρ] µm')
        return F(value)

    def at(self, delta) -> tuple[Rows, ...]:
        """All bands admitting an ordered sequence at this change bound."""
        d = self.change(delta)
        return simplify((substitute(q, d) for q in self.regions), M)

    def sections(self, delta, box: Box = SQUARE) -> tuple[Ranges, ...] | None:
        """Possible zᵢ at each check, conditioned on the entire history and box.

        None means impossible. Individual coordinates cannot in general be
        selected independently. Use realize() to obtain a common sequence.
        """
        return _sections(self, self.change(delta), box)

    def realize(self, m, p, delta, *, zeros=None) -> Witness:
        """Construct, or validate, one sequence with endpoints at the given band."""
        given((m, p))
        m, p, d = F(m), F(p), self.change(delta)
        if not self.box.admits(m, p):
            raise ValueError('different supplied edges')
        if zeros is None:
            path = _trace(self.pairs, self.kappa, self.rho, m, p, d)
        else:
            values = tuple(zeros)
            if (len(values) != len(self.pairs) or
                    any(type(v) not in (F, int) or abs(v) > self.rho for v in values)):
                raise ValueError('give one exact zero per check within the stated radius')
            path = tuple(map(F, values))
            for obs, z in zip(self.pairs, path, strict=True):
                spans = _zeros(_pair(obs, self.kappa), m, p, self.rho)
                if not any(contains(t, z) for t in spans):
                    raise ValueError('zero inconsistent with the observation')
        if any(abs(a-b) > d for a, b in pairwise(path)):
            raise ValueError('consecutive zeros too far apart')
        steps = tuple(_assign(s, m, p, z, self.kappa)
                      for s, z in zip(self.pairs, path, strict=True))
        return Witness(m, p, None, steps)


@lru_cache(maxsize=256)
def _sweeps(model: Calibration):
    """Keep both halves in (m,p,zᵢ), including the observation at the join."""
    def sweep(seq):
        return tuple(_prefixes(seq, model.kappa, model.rho, model.box))

    return tuple(zip(sweep(model.pairs), reversed(sweep(model.pairs[::-1])), strict=True))


@lru_cache(maxsize=4096)
def _sections(model, d, box):
    if not any(extent(restrict(rows, box), M) for rows in model.at(d)):
        return None
    out = []
    for prefix, suffix in _sweeps(model):
        spans = []
        for a, b in product(prefix, suffix):
            rows = collect(substitute(a, d), substitute(b, d))
            t = extent(restrict(rows, box), Z)
            if t:
                spans.append(t)
        if not spans:
            raise ArithmeticError('a feasible sequence lost a zero projection')
        out.append(merge(spans))
    return tuple(out)


def calibrate(pairs, kappa, rho, *, edges=None) -> Calibration:
    """Fit a finite ordered history, preserving every occurrence of a repeat."""
    pairs = tuple(pairs)
    if any(not isinstance(s, Pair) for s in pairs):
        raise ValueError('expected calibration observations with endpoint intervals')
    k, r = distance(kappa), distance(rho, 'zero radius')
    box = given(edges)
    if pairs:
        # Only the final prefix is needed here, including an early empty one.
        states, = deque(_prefixes(pairs, k, r, box), maxlen=1)
        regions = live((eliminate(q, Z) for q in states), 2*r)
    else:
        regions = (_edges(box),)
    return Calibration(pairs, k, r, box, regions)
