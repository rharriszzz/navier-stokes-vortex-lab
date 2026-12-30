"""R434. One uncertain physical zero on a separate linear position scale.

First eliminate both actual step magnitudes for each reading component.
For a common zero, intersect observations before projecting out z. For
the separate-zero control, project out z before intersecting. In either
case keep one fixed direction band and the same mismatch cap throughout.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_lag_edges_inverse import Box, FULL, H, ZERO
from .ring_lag_mismatch import distance, given, windows
from .ring_lag_report import Interval, Ranges, contains, intersect, merge
from .ring_lag_steps import HALF, NEG, POS, UNRESOLVED, Step, magnitudes
from .ring_lag_zero_constraints import (
    M, P, R, X, Y, Z, Row, Rows, axis, collect, drop, extent, fixed,
    restrict, sample, section, simplify,
)

ZERO_RANGE = Interval(-H, H, True, True)
RADIUS = (Row(Z, -R, ZERO), Row(-Z, -R, ZERO))


@dataclass(frozen=True)
class Pair:
    """One observation. Raw positions need not be in the wrapped offset interval."""
    step: Step
    plus: tuple[F, F] = (-H, 2*H)
    minus: tuple[F, F] = (-2*H, H)

    def __post_init__(self):
        if not isinstance(self.step, Step):
            raise ValueError('one calibration step required')
        for name in ('plus', 'minus'):
            ends = getattr(self, name)
            if (not isinstance(ends, (tuple, list)) or len(ends) != 2
                    or any(type(x) not in (F, int) for x in ends) or ends[0] > ends[1]):
                raise ValueError(f'expected two ordered exact positions for {name}')
            object.__setattr__(self, name, tuple(map(F, ends)))


class Assignment(NamedTuple):
    z: F
    x: F
    y: F
    r_plus: F
    r_minus: F


def _direction(edge, var, direction):
    return (Row(var, -edge, ZERO) if direction == UNRESOLVED
            else Row(edge, -var, ZERO, True))


@lru_cache(maxsize=4096)
def _pair(pair: Pair, k: F) -> tuple[Rows, ...]:
    """Union in m,p,z for one pair. The forward half step tests m, never p."""
    step = pair.step
    u, v = step.forward.direction, step.backward.direction
    if v == POS:
        return ()
    ordinary, negative, half = windows(step)
    branches = [(s, P) for s in ordinary if u != NEG]
    if half and u != POS:
        branches.append((HALF, M))
    common = (
        Row(X, Z, pair.plus[1]), Row(-X, -Z, -pair.plus[0]),
        Row(Z, -Y, pair.minus[1]), Row(-Z, Y, -pair.minus[0]),
        Row(X, -Y, k), Row(Y, -X, k), _direction(M, Y, v),
    )
    out = []
    for (x, edge), y in product(branches, negative):
        rows = collect(common, axis(X, x), axis(Y, y), (_direction(edge, X, u),))
        rows = drop(drop(rows, X), Y)
        if rows is not None:
            out.append(rows)
    return tuple(sorted(set(out)))


def _radius(rows):
    """Retain the radius, with z existentially quantified at that radius."""
    return drop(collect(rows, RADIUS), Z)


def _zeros(regions, m, p, rho):
    pin = (*fixed(M, m), *fixed(P, p), Row(Z, 0, rho), Row(-Z, 0, rho))
    return merge(t for rows in regions if (t := extent(collect(rows, pin), Z)))


def _origin(spans: Ranges) -> F:
    return ZERO if any(contains(t, ZERO) for t in spans) else sample(spans[0])


def _assign(pair, m, p, z, k):
    """Recover actual endpoints from the two independent raw position intervals."""
    a, b = pair.plus
    c, d = pair.minus
    step = pair.step
    forward, backward, _ = magnitudes(step, m, p)
    for i, j in product(forward, backward):
        u = intersect(i, Interval(a-z, b-z, True, True))
        v = intersect(j, Interval(z-d, z-c, True, True))
        if not (u and v):
            continue
        allowed = intersect(u, Interval(v.lo-k, v.hi+k, v.left, v.right))
        if allowed is None:
            continue
        x = sample(allowed)
        y = sample(intersect(v, Interval(x-k, x+k, True, True)))
        if not (a <= z+x <= b and c <= z-y <= d and abs(x-y) <= k
                and step.lo <= x <= step.hi and step.lo <= y <= step.hi
                and step.forward.accepts(x, m, p) and step.backward.accepts(-y, m, p)):
            raise ArithmeticError('raw endpoint reconstruction failed')
        return Assignment(z, x, y, z+x, z-y)
    raise ArithmeticError('no step assignment at a certified zero')


class Witness(NamedTuple):
    m: F
    p: F
    zero: F | None       # None for the control with a separate zero per pair.
    steps: tuple[Assignment, ...]


@dataclass(frozen=True)
class Calibration:
    pairs: tuple[Pair, ...]
    kappa: F
    separate: bool
    # Axes m,p,z for shared. Axes m,p,ρ for the separate-zero control.
    regions: tuple[Rows, ...]

    @property
    def axis(self):
        return R if self.separate else Z

    def ranges(self, box: Box = Box(FULL, FULL)) -> Ranges:
        """All z (or all feasible radii in the control) within an edge box."""
        return merge(t for r in self.regions if (t := extent(restrict(r, box), self.axis)))

    def at(self, rho) -> tuple[Rows, ...]:
        """All possible m,p at this radius, as a union of exact inequalities."""
        r = distance(rho, 'zero radius')
        if self.separate:
            return simplify((section(q, R, r) for q in self.regions), M)
        pin = (Row(Z, 0, r), Row(-Z, 0, r))
        return simplify((drop(collect(q, pin), Z) for q in self.regions), M)

    def zeros(self, m, p, rho=H) -> Ranges:
        """The actual common zero set at specified edges. Empty means impossible."""
        if self.separate:
            raise ValueError('no shared zero in this control')
        given((m, p))
        return _zeros(self.regions, F(m), F(p), distance(rho, 'zero radius'))

    def realize(self, m, p, rho, *, zero=None) -> Witness:
        """One physical assignment for every observation at the supplied band."""
        given((m, p))
        m, p, rho = F(m), F(p), distance(rho, 'zero radius')
        if self.separate:
            if zero is not None:
                raise ValueError('no shared zero in this control')
            if not any(contains(t, rho) for t in self.ranges(given((m, p)))):
                raise ValueError('infeasible band at this radius')
            origins = (_origin(_zeros(_pair(s, self.kappa), m, p, rho)) for s in self.pairs)
        else:
            spans = self.zeros(m, p, rho)
            if not spans or (zero is not None and (type(zero) not in (F, int)
                                                   or not any(contains(t, zero) for t in spans))):
                raise ValueError('infeasible band or zero at this radius')
            zero = _origin(spans) if zero is None else F(zero)
            origins = (zero,)*len(self.pairs)
        return Witness(m, p, zero, tuple(_assign(s, m, p, z, self.kappa)
                                       for s, z in zip(self.pairs, origins, strict=True)))


def calibrate(pairs, kappa, *, edges=None, separate=False) -> Calibration:
    """Fit the complete history with no discretization of m,p,z or the radius."""
    k = distance(kappa)
    pairs = tuple(pairs)
    if any(not isinstance(s, Pair) for s in pairs) or type(separate) is not bool:
        raise ValueError('expected position pairs and a boolean separate flag')
    box = given(edges)
    coord, span = (R, FULL) if separate else (Z, ZERO_RANGE)
    regions = (restrict(axis(coord, span), box),)
    # Identical observations with independent endpoints impose the same constraint.
    # Keep the entire input for reconstruction, including repeats.
    for s in dict.fromkeys(pairs):
        options = _pair(s, k)
        if separate:
            options = tuple(_radius(r) for r in options)
        regions = simplify((collect(a, b) for a, b in product(regions, options)), coord)
        if not regions:
            break
    return Calibration(pairs, k, separate, regions)
