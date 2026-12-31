"""R435. Exact first allowed changes and simultaneous matches for one record."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import pairwise

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import Tile, ZERO
from .ring_lag_edges_regions import decisions
from .ring_lag_mismatch_audit import Slice, Target, _union, thresholds
from .ring_lag_report import Interval, Ranges, contains, merge
from .ring_lag_sequence import SQUARE, Calibration, calibrate
from .ring_lag_sequence_constraints import combine, lift, onset
from .ring_lag_zero_audit import Piece, hull
from .ring_lag_zero_constraints import M, P, Rows, axis, point, restrict, simplify

MODES = ('ordered', 'tight', 'closed')


def _key(cut):
    # A real event can occur at the included maximum 2ρ, even at 0.8.
    return (True,) if cut is None else (False, cut.radius, not cut.attained)


@lru_cache(maxsize=16384)
def _first(regions, maximum, tests, close=False):
    """Admit a relaxed limit only once its own original branch exists."""
    candidates = []
    for q in regions:
        if close:
            weak = tuple(row._replace(strict=False) for row in q)
            tested = onset(combine(weak, tests), maximum)
            cut = max(onset(q, maximum), tested, key=_key)
        else:
            cut = onset(combine(q, tests), maximum)
        if cut is not None:
            candidates.append(cut)
    return min(candidates, key=_key, default=None)


def _entry(model, box, control):
    tests = lift((*axis(M, box.minus), *axis(P, box.plus)))
    if not control:
        return _first(model.regions, model.maximum, tests)
    # Tight individual intervals touch a rectangle iff all four side
    # tests can be passed, with a potentially different fit for each.
    return max((_first(model.regions, model.maximum, (t,), control == 'closed')
                for t in tests), key=_key)


def _timeline(tiles, cuts, maximum):
    events = {(ZERO, False): []}
    for i, cut in enumerate(cuts, 1):
        if cut is not None:
            events.setdefault((cut.radius, not cut.attained), []).append(i)
    reached = set()
    for (a, strict), (b, end) in pairwise([*sorted(events), (maximum, True)]):
        reached.update(events[a, strict])
        masks = _union(tiles[i-1].masks for i in reached)
        yield Slice(Interval(a, b, not strict, end), tuple(sorted(reached)), masks)


@dataclass(frozen=True)
class Audit:
    bands: tuple[Rows, ...]
    pieces: tuple[Piece, ...]
    stage: Slice
    history_only: bool

    @property
    def union(self):
        return self.stage.union

    @property
    def state(self):
        if not self.pieces:
            return 'impossible history'
        if self.history_only:
            return 'possible history'
        return 'impossible target' if self.union is None else 'possible'

    @property
    def joint(self) -> Piece | None:
        return next((p for p in self.pieces if p.masks is not None and p.masks == self.union), None)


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

    def support(self, indices, delta) -> tuple[Ranges, ...] | None:
        """Marginal zero sets for the union of the requested tiles."""
        if self.mode != 'ordered':
            raise ValueError('edge intervals carry no zero sequence')
        d = self.model.change(delta)
        hits = []
        for i in indices:
            if type(i) is not int or not 1 <= i <= len(self.tiles):
                raise ValueError('unknown tile')
            spans = self.model.sections(d, self.tiles[i-1].box)
            if spans is not None:
                hits.append(spans)
        if not hits:
            return None
        return tuple(merge(t for spans in group for t in spans)
                     for group in zip(*hits, strict=True))

    def at(self, delta) -> Audit:
        """At fixed Δ, recompute the reachable tiles and construct each fit."""
        d = self.model.change(delta)
        bands = self.model.at(d)
        physical = self.mode == 'ordered'
        if not physical:
            bands = hull(bands, close=self.mode == 'closed')
        pieces = []
        for i, tile in enumerate(self.tiles, 1):
            hits = simplify((restrict(q, tile.box) for q in bands), M)
            if not hits:
                continue
            m, p = point(hits[0])
            if self.target and decisions(*self.target.at(m, p)) != tile.masks:
                raise ArithmeticError('forward record disagrees with the edge tile')
            witness = self.model.realize(m, p, d) if physical else None
            pieces.append(Piece(i, tile.masks, m, p, witness))
        stage, = (s for s in self.stages if contains(s.span, d))
        if stage.tiles != tuple(t.tile for t in pieces) or stage.union != _union(t.masks for t in pieces):
            raise ArithmeticError('fixed change and projected thresholds disagree')
        return Audit(bands, tuple(pieces), stage, self.target is None)


def analyze(model: Calibration, target: Target | None = None, *, control=None) -> Analysis:
    """With no target, test calibration alone over the full change interval."""
    if target is not None and not isinstance(target, Target):
        raise ValueError('expected a target report')
    if control not in (None, 'tight', 'closed'):
        raise ValueError('unknown edge-range control')
    tiles = target.tiles() if target else (Tile(SQUARE, None),)
    cuts = tuple(_entry(model, t.box, control) for t in tiles)
    stages = tuple(_timeline(tiles, cuts, model.maximum))
    return Analysis(control or 'ordered', model, target, tiles, cuts, stages)


def compare(pairs, kappa, rho, target: Target | None = None, *, edges=None) -> dict[str, Analysis]:
    """Ordered calibration, then the tight and closed individual edge intervals."""
    model = calibrate(pairs, kappa, rho, edges=edges)
    out = {mode: analyze(model, target, control=None if mode == 'ordered' else mode)
           for mode in MODES}
    for a, b, c in zip(*(x.cuts for x in out.values()), strict=True):
        if not _key(a) >= _key(b) >= _key(c):
            raise ArithmeticError('a relaxation lost a tile')
    return out
