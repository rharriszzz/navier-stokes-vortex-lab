"""R433. Conditional decisions and sharp thresholds for one saved record.

For fixed κ intersect the calibration with the R431 edge tiles. As κ
increases, a tile can enter but never leave. Endpoints and the gaps
between them are separate events. See r433/REPLAY.md for completeness.
"""
from fractions import Fraction as F
from itertools import combinations, pairwise
from typing import NamedTuple

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import FULL, H, ZERO, Box, Tile
from .ring_lag_edges_regions import decisions
from .ring_lag_mismatch import Band, Bands, Interval, bounds, calibrate, given, history, realize, windows
from .ring_lag_report_regions import Masks
from .ring_lag_steps_audit import COUNTS, Target, combine


class Piece(NamedTuple):
    zone: Band
    tile: int
    masks: Masks | None


def _union(values) -> Masks | None:
    feasible = [m for m in values if m is not None]
    if not feasible:
        return None
    return tuple(tuple(sorted({n for m in feasible for n in m[i]})) for i in range(len(COUNTS)))


class Audit(NamedTuple):
    zones: Bands
    pieces: tuple[Piece, ...]
    union: Masks | None
    joint: tuple[F, F] | None

    @property
    def state(self):
        if not self.zones:
            return 'impossible history'
        return 'impossible target' if self.union is None else 'possible'


def evaluate(zones: Bands, target: Target) -> Audit:
    """Partition a fixed calibration exactly. A failed target is still a history."""
    tiles = target.tiles()
    pieces = tuple(Piece(q, i, masks)
                   for z in zones for i, (box, masks) in enumerate(tiles, 1)
                   if (q := z.clip(box)))
    union = _union(t.masks for t in pieces)
    if union is None:
        return Audit(zones, pieces, None, None)
    joint = combine(target.direction, [t.zone.point() for t in pieces if t.masks is not None])
    if ([t.masks for t in pieces if t.zone.admits(*joint)] != [union]
            or decisions(*target.at(*joint)) != union):
        raise ArithmeticError('single-band certificate failed')
    return Audit(zones, pieces, union, joint)


def compare(steps, target: Target, kappa, *, edges=None) -> dict[str, Audit]:
    """Actual history and two controls that discard information after calibration."""
    steps = history(steps)
    zones = calibrate(steps, kappa, edges=edges)
    actual = evaluate(zones, target)
    if actual.joint is not None:
        realize(steps, *actual.joint, kappa)
    tight = evaluate(bounds(zones), target)
    closed = evaluate(bounds(zones, close=True), target)
    if tight.union != actual.union:
        raise ArithmeticError('tight edge bounds changed the union')
    if actual.union is not None:
        if closed.union is None or any(not set(x) <= set(y)
                                       for x, y in zip(actual.union, closed.union, strict=True)):
            raise ArithmeticError('closing endpoints lost a match')
    return dict(actual=actual, bounds=tight, closed=closed)


class Slice(NamedTuple):
    """A maximal κ interval on which the same target tiles can be reached."""
    span: Interval
    tiles: tuple[int, ...]
    union: Masks | None


def events(steps, tiles, initial: Box) -> tuple[F, ...]:
    """All candidate mismatch thresholds, including unattained infima.

    In a component of the history the remaining constraints involve
    only zero, m and p. A simple cycle has at most three edges. Its
    only constants can be a lower and an upper endpoint.
    """
    levels = {ZERO, H}
    for step in steps:
        positive, negative, _ = windows(step)
        for t in positive+negative:
            levels.update(t[:2])
    for box in (initial, *(t.box for t in tiles)):
        for t in box:
            levels.update(t[:2])
    values = {(b-a)/n for a, b in combinations(sorted(levels), 2) for n in (1, 2, 3)}
    return tuple(sorted(values | {ZERO, H}))


def _cells(cuts):
    for lo, hi in pairwise(cuts):
        yield Interval(lo, lo, True, True)
        yield Interval(lo, hi, False, False)
    yield Interval(H, H, True, True)


def sweep(steps, target: Target | None = None, *, edges=None) -> tuple[Slice, ...]:
    """All bounds from zero through h. With no target only history feasibility matters."""
    steps = history(steps)
    initial = given(edges)
    tiles = target.tiles() if target is not None else (Tile(Box(FULL, FULL), None),)

    def reached(k):
        zones = calibrate(steps, k, edges=edges)
        return tuple(i for i, t in enumerate(tiles, 1) if any(z.clip(t.box) for z in zones))

    def part(span, indices):
        return Slice(span, indices, _union(tiles[i-1].masks for i in indices))

    left, right = reached(ZERO), reached(H)
    if left == right:
        return (part(FULL, left),)
    cells = tuple(_cells(events(steps, tiles, initial)))
    starts = [(0, left)]

    def split(a, here, b, there):
        # Monotone set inclusion certifies the entire intervening range when equal.
        if here == there:
            return
        if not set(here) <= set(there):
            raise ArithmeticError('increasing the mismatch bound removed an edge tile')
        if b == a+1:
            starts.append((b, there))
            return
        mid = (a+b)//2
        cell = cells[mid]
        active = reached((cell.lo+cell.hi)/2)
        split(a, here, mid, active)
        split(mid, active, b, there)

    split(0, left, len(cells)-1, right)
    out = []
    for (a, indices), (b, _) in pairwise([*starts, (len(cells), ())]):
        lo, hi = cells[a], cells[b-1]
        out.append(part(Interval(lo.lo, hi.hi, lo.left, hi.right), indices))
    return tuple(out)


def first(slices, test) -> Onset | None:
    """The infimum and its inclusion flag, or None if the condition never holds."""
    return next((Onset(row.span.lo, row.span.left) for row in slices if test(row)), None)


def thresholds(slices, numbers) -> dict[str, Onset | None]:
    """First feasible history, target and matches in the specified geometry pool."""
    pool = set(numbers)
    result = dict(history=first(slices, lambda t: t.tiles),
                  target=first(slices, lambda t: t.union is not None))
    for i, key in enumerate(COUNTS):
        result[key] = first(slices, lambda t: t.union is not None and not pool.isdisjoint(t.union[i]))
    return result
