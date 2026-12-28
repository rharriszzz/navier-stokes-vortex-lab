"""R426. Locate exactly what treating a calibration arc as a union would miss.

Use R425 for the set of common true lags. For each order the extra
possibilities require crossing one of a short list of closed segments.
A single point stands for a segment of zero length. The endpoints
below are in µm, in one lift of the circle.
"""
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple

from .ring_exact_lag_regions import bands as exact_bands
from .ring_lag_arc import D, H, Onset, Span, validate, wrap

W = 1-D
ZERO = F(0)


def segments(n: int, a: F, b: F, choice: str) -> tuple[Span, ...]:
    """An arc must extend strictly beyond both ends. Use any translate by δ."""
    validate(a, b, 0, 0, choice)
    if n not in (22, 177, 481, 1425, 1577, 1893, 2205):
        raise ValueError('unknown geometry')
    a, b = F(a), F(b)
    if n == 2205:
        return ()
    if n in (22, 1893):
        if choice == 'none':
            if n == 1893:
                a, b = -b, -a
            if b > W:
                return ((ZERO, max(ZERO, a-W)),)
            if a < -W:
                return ((ZERO, 3*W+a),)
        if choice == 'lower':
            if n == 22 and b > W and a < H:
                return ((ZERO, max(W, a)),)
            if n == 1893:
                if a < -W:
                    return ((ZERO, W),)
                if b > W:
                    return ((ZERO, 3*W-b),)
        return ()

    # Reflect the center interval for 177 and 481, leaving the lag unchanged.
    p, q = (-a, -b) if n in (1425, 1577) else (b, a)
    aligned = n in (1425, 177)
    single = W < p < H and p == q
    outer = q > W and p+q < 3*W
    if choice == 'none' or choice == 'lower' and n == 177:
        if aligned and 0 < 2*p <= W and q >= -W:
            return ((p-W, -p),)
    if choice == 'lower' and single and 2*p > 3*W:
        if n == 1425:
            return ((-p, -p),)
        if n in (177, 481):
            return ((p-3*W, p-3*W),)

    out = set()
    if choice == 'two':
        if aligned and 0 < p <= W and -W <= q < 0:
            out.add((ZERO, ZERO))
        if aligned and outer:
            out.update(((-W, q-H), (3*W-q, H)))
        if single and (aligned or 2*p > 3*W):
            out.add((p-3*W, p-3*W))
        if single and aligned:
            out.add((-p, -p))
    if choice == 'all':
        if aligned and (p > 0 > q or p > -W > q or p > W and q < H):
            out.add((ZERO, ZERO))
        if aligned and W <= q and W < p < H:
            out.add((-W, q-H))
        if W < q < H:
            out.add((p-W, W))
        if not aligned and outer:
            out.add((3*W-q, H))
        if single:
            out.update(((p-3*W, p-3*W), (p, p)))
    return tuple(sorted(out))


class Limits(NamedTuple):
    """Exact nominal answer and the two radius thresholds, with equality recorded."""
    exact: bool
    union: Onset | None
    arc: Onset | None

    def strict(self) -> Span | None:
        """The extra match is present exactly on this (lower, upper] radius range."""
        upper = self.union.radius if self.union else H
        if self.arc and self.arc.radius < upper:
            return self.arc.radius, upper
        return None

    def decisions(self, eta: F) -> tuple[bool, bool, bool]:
        return (self.exact, bool(self.union and self.union.admits(eta)),
                bool(self.arc and self.arc.admits(eta)))


@lru_cache(maxsize=8192, typed=True)
def limits(n, pair, a, b, ell, choice='two') -> Limits:
    """Compute both onsets from earlier exact bands and the additional segments."""
    validate(a, b, ell, 0, choice)
    shared = exact_bands(pair, D, a, b, choice)
    if any(t.contains(ell) for t in shared):
        return Limits(True, Onset(ZERO, True), Onset(ZERO, True))
    # The nearest boundary may be on the other side of the wrap.
    union = min((abs(wrap(t-ell)) for span in shared for t in (span.lo, span.hi)), default=H)
    arc = union
    for lo, hi in segments(n, a, b, choice):
        arc = min(arc, (hi-lo)/2 + abs(wrap((lo+hi)/2-ell)))
    return Limits(False, Onset(union, False) if union < H else None,
                  Onset(arc, False) if arc < H else None)
