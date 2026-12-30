"""R434. Sharp zero radii and order lists for one fixed target.

Each target tile has a constant list for every saved choice. Admit a
tile only if a single band meets the entire history there. A union
of several lists need not occur at any one admissible band.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise
from typing import NamedTuple

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import Box, FULL, H, ZERO, Tile
from .ring_lag_edges_regions import decisions
from .ring_lag_mismatch import distance
from .ring_lag_mismatch_audit import COUNTS, Slice, Target, _union, thresholds
from .ring_lag_report import Interval, Ranges, contains, intersect, merge
from .ring_lag_report_regions import Masks, minimum
from .ring_lag_zero import Calibration, Witness, calibrate
from .ring_lag_zero_constraints import (
    M, P, Z, Row, Rows, axis, collect, extent, point, restrict, simplify,
)

MODES = ('shared', 'separate', 'tight', 'closed')


def earliest(spans, separate=False) -> Onset | None:
    """Distance from zero, with contact. Separate spans are already radii."""
    def key(t):
        if separate or t.lo >= ZERO:
            return t.lo, not t.left
        if t.hi <= ZERO:
            return -t.hi, not t.right
        return ZERO, False

    best = min(map(key, spans), default=None)
    return Onset(best[0], not best[1]) if best else None


def _key(cut):
    return (cut.radius, not cut.attained) if cut else (2*H, False)


@lru_cache(maxsize=16384)
def _side(regions, test: Row, closed: bool):
    """First radius at which this side of a tile meets the marginal range.

    For the closed control weaken strict inequalities only at radii
    where the original component is nonempty. The edge test itself
    always keeps its original endpoint flag.
    """
    candidates = []
    for rows in regions:
        active = earliest((extent(rows, Z),))
        if closed:
            rows = tuple(Row(i, j, c) for i, j, c, _ in rows)
        s = extent(collect(rows, (test,)), Z)
        if s:
            candidates.append(max(active, earliest((s,)), key=_key))
    return min(candidates, key=_key, default=None)


def _relaxed(regions, box, closed):
    # Each lower or upper test can use its own calibrated witness.
    sides = (*axis(M, box.minus), *axis(P, box.plus))
    return max((_side(regions, test, closed) for test in sides), key=_key)


def hull(regions, *, close=False) -> tuple[Rows, ...]:
    """Tight individual edge intervals after the full joint fit at a fixed radius."""
    if not regions:
        return ()

    def projected(var):
        spans = merge(extent(r, var) for r in regions)
        a, b = spans[0], spans[-1]
        return axis(var, Interval(a.lo, b.hi, close or a.left, close or b.right))

    return (collect(projected(M), projected(P)),)


class Piece(NamedTuple):
    tile: int
    masks: Masks | None
    m: F
    p: F
    witness: Witness | None       # Edge-range controls carry no calibration witness.


@dataclass(frozen=True)
class Audit:
    mode: str
    rho: F
    bands: tuple[Rows, ...]
    pieces: tuple[Piece, ...]
    union: Masks | None
    history_only: bool

    @property
    def state(self):
        if not self.pieces:
            return 'impossible history'
        if self.history_only:
            return 'possible history'
        return 'impossible target' if self.union is None else 'possible'

    @property
    def joint(self) -> Piece | None:
        """An actual tile with all four full lists, if such a tile exists."""
        return next((t for t in self.pieces if t.masks is not None and t.masks == self.union), None)


def _timeline(tiles, cuts):
    events = {(ZERO, False): []}
    for i, cut in enumerate(cuts, 1):
        if cut:
            events.setdefault(_key(cut), []).append(i)
    reached = set()
    stages = []
    for (a, strict), (b, end) in pairwise([*sorted(events), (H, True)]):
        reached.update(events[a, strict])
        masks = _union(tiles[i-1].masks for i in reached)
        stages.append(Slice(Interval(a, b, not strict, end), tuple(sorted(reached)), masks))
    return tuple(stages)


@dataclass(frozen=True)
class Analysis:
    mode: str
    model: Calibration
    target: Target | None
    tiles: tuple[Tile, ...]
    cuts: tuple[Onset | None, ...]
    stages: tuple[Slice, ...]

    def thresholds(self, pool):
        return thresholds(self.stages, pool)

    def support(self, indices, rho=H) -> Ranges:
        """Exact common zero set for the union of a selection of tiles."""
        if self.mode != 'shared':
            raise ValueError('only the joint calibration has a shared zero')
        r = distance(rho, 'zero radius')
        allowed = Interval(-r, r, True, True)
        spans = []
        for i in indices:
            if type(i) is not int or not 1 <= i <= len(self.tiles):
                raise ValueError('unknown tile')
            for s in self.model.ranges(self.tiles[i-1].box):
                cut = intersect(s, allowed)
                if cut:
                    spans.append(cut)
        return merge(spans)

    def at(self, rho) -> Audit:
        """Check every tile against the fixed-radius constraints and reconstruct it."""
        rho = distance(rho, 'zero radius')
        bands = self.model.at(rho)
        control = self.mode in ('tight', 'closed')
        if control:
            bands = hull(bands, close=self.mode == 'closed')
        pieces = []
        for i, tile in enumerate(self.tiles, 1):
            hits = simplify((restrict(q, tile.box) for q in bands), M)
            if not hits:
                continue
            m, p = point(hits[0])
            if self.target and decisions(*self.target.at(m, p)) != tile.masks:
                raise ArithmeticError('forward record disagrees with the edge tile')
            witness = None if control else self.model.realize(m, p, rho)
            pieces.append(Piece(i, tile.masks, m, p, witness))
        result = Audit(self.mode, rho, bands, tuple(pieces), _union(t.masks for t in pieces),
                       self.target is None)
        stage, = (s for s in self.stages if contains(s.span, rho))
        if stage.tiles != tuple(t.tile for t in pieces) or stage.union != result.union:
            raise ArithmeticError('fixed radius and projected onsets disagree')
        return result


def analyze(model: Calibration, target: Target | None = None, *, control=None) -> Analysis:
    """With no target, keep just history feasibility and its witness."""
    if target is not None and not isinstance(target, Target):
        raise ValueError('expected a target report')
    if control not in (None, 'tight', 'closed') or control and model.separate:
        raise ValueError('edge-range controls require a shared zero')
    mode = control or ('separate' if model.separate else 'shared')
    tiles = target.tiles() if target else (Tile(Box(FULL, FULL), None),)
    if control:
        cuts = tuple(_relaxed(model.regions, t.box, mode == 'closed') for t in tiles)
    else:
        cuts = tuple(earliest(model.ranges(t.box), model.separate) for t in tiles)
    return Analysis(mode, model, target, tiles, cuts, _timeline(tiles, cuts))


def compare(pairs, kappa, target: Target | None = None, *, edges=None) -> dict[str, Analysis]:
    """Shared zero, one zero per pair, and two controls after fitting jointly."""
    joint = calibrate(pairs, kappa, edges=edges)
    separate = calibrate(joint.pairs, kappa, edges=edges, separate=True)
    out = dict(shared=analyze(joint, target), separate=analyze(separate, target),
               tight=analyze(joint, target, control='tight'),
               closed=analyze(joint, target, control='closed'))
    for a, b, c, d in zip(*(r.cuts for r in out.values()), strict=True):
        if not (_key(a) >= _key(b) and _key(a) >= _key(c) >= _key(d)):
            raise ArithmeticError('a relaxation lost a tile')
    return out


def _count(rows):
    # Each surviving alert vertex is distinct. Choose one edge per accurate
    # vertex for a matching, and all those accurate vertices for a cover.
    return len({r[:2]+tuple(sorted(r[5:])) for r in rows})


class Outcome(NamedTuple):
    lists: tuple[tuple[int, ...], ...]
    disjoint: tuple[int, ...]
    maximum: tuple[int, ...]
    joint: int | None             # Tile attaining all selected lists
    full: tuple[int | None, ...]  # A tile attaining each individual list
    together: int | None          # Tile attaining all disjoint maxima
    best: tuple[int, ...]         # A tile for each attained disjoint maximum
    least: str
    costs: tuple[str, ...]


@lru_cache(maxsize=4096)
def _tally(group, masks):
    rows = [group.matches(m) for m in masks]
    return tuple(tuple(int(r[2]) for r in g) for g in rows), tuple(map(_count, rows))


def outcome(group, tiles, stage) -> Outcome | None:
    """Separate unions from maxima achievable at one setting for this selection."""
    if stage.union is None or not group.size:
        return None
    lists, disjoint = _tally(group, stage.union)
    local = {i: _tally(group, tiles[i-1].masks) for i in stage.tiles
             if tiles[i-1].masks is not None}
    joint = next((i for i, (q, _) in local.items() if q == lists), None)
    full = tuple(next((i for i, (q, _) in local.items() if q[j] == v), None)
                 for j, v in enumerate(lists))
    maximum = tuple(max(n[j] for _, n in local.values()) for j in range(len(COUNTS)))
    together = next((i for i, (_, n) in local.items() if n == maximum), None)
    best = tuple(next(i for i, (_, n) in local.items() if n[j] == v) for j, v in enumerate(maximum))
    costs = tuple(sorted({minimum(tiles[i-1].masks, group.numbers) for i in local}))
    least = minimum(stage.union, group.numbers)
    if least != costs[-1]:
        raise ArithmeticError('nested choices disagree')
    return Outcome(lists, disjoint, maximum, joint, full, together, best, least, costs)
