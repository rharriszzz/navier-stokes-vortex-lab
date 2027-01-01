"""R438. Which measurements share the linear scale correction?

The local coordinate Z in the R437 elimination code now means w, the
zero in the coordinates of the *indicated endpoints*. The physical zero
is z = w + u on the same scale, z = w with fixed endpoints. Consequently
both signed changes and change caps can be applied directly to w.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product
from typing import NamedTuple

from . import ring_lag_bias as bias
from .ring_lag_bias import U, W
from .ring_lag_bias_audit import Analysis, Target, analyze as _analyze
from .ring_lag_edges_inverse import Box, ZERO
from .ring_lag_mismatch import distance, given
from .ring_lag_readings import _path
from .ring_lag_report import Interval, Ranges, contains, merge
from .ring_lag_sequence import SQUARE, _meet
from .ring_lag_zero import Assignment, Pair, _assign, _origin, _pair
from .ring_lag_zero_constraints import (
    M, P, R, Z, Row, Rows, axis, collect, drop, extent, fixed, point, restrict,
    sample, section, simplify,
)

MODES = ('fixed', 'scale')


class Indicated(NamedTuple):
    w: F
    a_plus: F
    a_minus: F


class Witness(NamedTuple):
    m: F
    p: F
    correction: F
    steps: tuple[Assignment, ...]  # physical z, x, y, r+, r−
    indicated: tuple[Indicated, ...]


def _local(pair, k, radius, reading, allowance, shift, origin):
    """Apply the radius to z, and the zero reading to z−u if present."""
    rows = (Row(Z, shift, origin+radius), Row(-Z, -shift, radius-origin))
    if reading is not None:
        v = 0 if shift else -U
        rows += (Row(Z, v, reading+allowance), Row(-Z, -v, allowance-reading))
    return tuple(q for opt in _pair(pair, k) if (q := collect(opt, rows)) is not None)


def _physical(rows: Rows | None) -> Interval | None:
    """Tight range of w+u in one component. Never add separate marginals."""
    q = drop(drop(rows, M), P)
    w = extent(q, Z)
    if not w:
        return None
    u = extent(q, U)
    # The two upper ends meet in the closure unless the explicit sum
    # cap intervenes. A cap tied with a marginal bound must also close.
    upper, right = min([(w.hi+u.hi, w.right and u.right)] +
                       [(v, not s) for i, j, v, s in q if (i, j) == (Z, U)])
    below, left = min([(-w.lo-u.lo, w.left and u.left)] +
                      [(v, not s) for i, j, v, s in q if (i, j) == (-Z, -U)])
    return Interval(-below, upper, left, right)


@lru_cache(maxsize=8192)
def _sections(model, b, box):
    regions = bias._slice(model, b, box)
    if not regions:
        return None
    result = tuple(merge(t for q, obs in product(regions, group)
                         if (t := _physical(collect(q, obs)))) for group in model.options)
    if not all(result):
        raise ArithmeticError('lost a physical zero in a feasible history')
    return result


@dataclass(frozen=True)
class Calibration(bias.Calibration):
    """Only the shared-u branch of R437 is used, with two choices of local rows.

    The inherited first, at, offsets, changes, limits, upper, lower and fit
    operations require only the projected rows and translation-invariant
    differences. Absolute positions and every physical witness are built here.
    """

    mode: str
    origin: F

    @property
    def shift(self) -> int:
        return U if self.mode == 'scale' else 0

    def relative(self, beta, box: Box = SQUARE) -> tuple[Ranges, ...] | None:
        """Marginals of w, each relative to the indicated endpoints."""
        return super().sections(beta, box)

    def sections(self, beta, box: Box = SQUARE) -> tuple[Ranges, ...] | None:
        """Physical zero marginals. The same u is required in all checks."""
        b = self.bound(beta)
        return _sections(self, b, box) if self.shift else self.relative(b, box)

    def _path(self, zeros):
        values = tuple(zeros)
        if len(values) != len(self.pairs) or any(
                type(z) not in (int, F) or abs(z-self.origin) > self.rho for z in values):
            raise ValueError('expected one physical zero in the given radius per check')
        return tuple(map(F, values))

    def window(self, relative, beta=None) -> Interval | None:
        """All u for these w on the linear scale. Check the step data separately."""
        values = tuple(relative)
        if len(values) != len(self.pairs) or any(type(w) not in (F, int) for w in values):
            raise ValueError('expected one exact relative position per check')
        b = self.maximum if beta is None else self.bound(beta)
        lo, hi = -b, b
        for w, c in zip(values, self.readings, strict=True):
            if self.shift:
                if c is not None and abs(w-c) > self.epsilon:
                    return None
                center, width = self.origin-w, self.rho
            else:
                if abs(w-self.origin) > self.rho:
                    return None
                if c is None:
                    continue
                center, width = w-c, self.epsilon
            lo, hi = max(lo, center-width), min(hi, center+width)
        return Interval(lo, hi, True, True) if lo <= hi else None

    def _pinned(self, allowed, box, path):
        """A proposed physical path can restrict u even with no indications."""
        # Some observations put no bound on u by themselves.
        domain = axis(U, Interval(-self.maximum, self.maximum, True, True))
        for z, group in zip(path, self.options, strict=True):
            pin = (Row(Z, self.shift, z), Row(-Z, -self.shift, -z))
            spans = merge(s for obs in group
                          if (s := extent(collect(restrict(obs, box), pin, domain), U)))
            allowed = _meet(allowed, spans)
            if not allowed:
                break
        return allowed

    def realize(self, m, p, beta, *, zeros=None, cap=None, correction=None) -> Witness:
        """Select u first. Optional zeros are physical, including at unread checks."""
        box = given((m, p))
        m, p, b = F(m), F(p), self.bound(beta)
        if cap is not None:
            cap = bias._value(cap, self.maximum, 'change cap')
        if correction is not None and (type(correction) not in (F, int) or abs(correction) > b):
            raise ValueError('expected one exact correction in [−β,β]')
        path = None if zeros is None else self._path(zeros)
        if cap is not None and path is None:
            rows = simplify((restrict(q, box) for q in bias._capped(self, b, cap)), M)
        else:
            rows = bias._slice(self, b, box)
        allowed = merge(extent(q, U) for q in rows)
        if path is not None and allowed:
            allowed = self._pinned(allowed, box, path)
        if not allowed or correction is not None and not any(contains(t, correction) for t in allowed):
            raise ValueError('infeasible band, correction, zero path or change cap')
        u = _origin(allowed) if correction is None else F(correction)
        delta = u if self.shift else ZERO
        if path is None:
            pinned = simplify((collect(q, fixed(U, u)) for q in rows), M)
            path = tuple(w+delta for w in _path(bias._positions(pinned, self.options, b), cap))
        if cap is not None and any(abs(t-s) > cap for s, t in pairwise(path)):
            raise ValueError('exceeded proposed change cap')
        steps, indications = [], []
        for pair, z, c in zip(self.pairs, path, self.readings, strict=True):
            w, x, y, a, d = _assign(pair, m, p, z-delta, self.kappa)
            r, t = a+delta, d+delta
            if (abs(z-self.origin) > self.rho or (r-z, z-t) != (x, y)
                    or c is not None and abs(z-c-u) > self.epsilon):
                raise ArithmeticError('physical assignment failed the original checks')
            steps.append(Assignment(z, x, y, r, t))
            indications.append(Indicated(w, a, d))
        return Witness(m, p, u, tuple(steps), tuple(indications))

    def extreme(self, beta, *, tolerance=F(1, 10**6)) -> Witness | None:
        """Realize a sharp change in w, then translate both positions by the same amount."""
        b = self.bound(beta)
        if type(tolerance) not in (int, F) or tolerance <= 0:
            raise ValueError('expected a positive exact tolerance in µm')
        best = self.upper(b)
        if not best:
            return None
        value, closed, i, sign = best
        if not i:
            return self.realize(*point(self.at(b)[0]), b)
        test = (Row(sign*Z, -sign*W, -value if closed else tolerance-value, not closed),)
        for q in bias._two(self, i):
            rows = collect(section(q, R, b), test)
            if extent(rows, M) is None:
                continue
            m, p = point(rows)
            u = bias._choose(rows, m, p)
            joint = collect(rows, fixed(M, m), fixed(P, p), fixed(U, u))
            first = sample(extent(joint, Z))
            second = sample(extent(section(joint, Z, first), W))
            path = [s.z for s in self.realize(m, p, b, correction=u).steps]
            delta = u if self.shift else ZERO
            path[i-1:i+1] = first+delta, second+delta
            return self.realize(m, p, b, zeros=path, correction=u)
        raise ArithmeticError('no witness for the winning transition')


def calibrate(pairs, kappa, rho, readings=None, epsilon=0, *, mode='fixed', edges=None,
              origin=0) -> Calibration:
    """Keep one u, one pair of edges and an independently fixed physical interval."""
    pairs = tuple(pairs)
    if mode not in MODES or type(origin) not in (int, F):
        raise ValueError('expected fixed or scale and an exact physical origin')
    if not all(isinstance(s, Pair) for s in pairs):
        raise ValueError('expected calibration pairs with indicated endpoints')
    k, r, box = distance(kappa), distance(rho, 'zero radius'), given(edges)
    e, origin = bias._value(epsilon, 2*r, 'individual allowance ε₀'), F(origin)
    values = (None,)*len(pairs) if readings is None else tuple(readings)
    if len(values) != len(pairs) or any(c is not None and (
            type(c) not in (int, F) or abs(c-origin) > r) for c in values):
        raise ValueError('supply one zero indication within the radius or None per check')
    values = tuple(None if c is None else F(c) for c in values)
    shift = U if mode == 'scale' else 0
    options = tuple(_local(s, k, r, c, e, shift, origin) for s, c in zip(pairs, values, strict=True))
    domain = (*axis(R, Interval(ZERO, 2*r, True, True)), Row(U, -R, ZERO), Row(-U, -R, ZERO))
    joint = (restrict(domain, box),)
    for group in options:
        local = tuple(drop(obs, Z) for obs in group)
        joint = simplify((collect(q, v) for q, v in product(joint, local)), R)
        if not joint:
            break
    regions = simplify((drop(q, U) for q in joint), R)
    return Calibration(pairs, k, r, values, e, False, box, options, joint, regions, mode, origin)


def analyze(model: Calibration, target: Target | None = None) -> Analysis:
    """Cut the joint history with the original target tiles."""
    return replace(_analyze(model, target), mode=model.mode)


def compare(pairs, kappa, rho, readings=None, epsilon=0, target=None, *, edges=None, origin=0):
    """Vary only β, without presuming that either interpretation relaxes the other."""
    h, c = tuple(pairs), None if readings is None else tuple(readings)
    checks = {mode: analyze(calibrate(h, kappa, rho, c, epsilon, mode=mode, edges=edges,
                                      origin=origin), target) for mode in MODES}
    fixed_check, scale_check = checks.values()
    if fixed_check.stages[0].tiles != scale_check.stages[0].tiles:
        raise ArithmeticError('different tiles at β = 0')
    return checks
