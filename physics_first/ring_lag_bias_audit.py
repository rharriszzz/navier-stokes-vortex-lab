"""R437. History and target thresholds for one correction or separate ones."""
from dataclasses import dataclass

from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import Tile
from .ring_lag_edges_regions import decisions
from .ring_lag_mismatch_audit import Slice, Target, _union, thresholds
from .ring_lag_report import contains, merge
from .ring_lag_sequence import SQUARE
from .ring_lag_sequence_audit import Audit, _key, _timeline
from .ring_lag_bias import Calibration, calibrate
from .ring_lag_zero_audit import Piece
from .ring_lag_zero_constraints import M, point, restrict, simplify

MODES = ('shared', 'separate')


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

    def support(self, indices, beta):
        """Marginals for the specified target tiles, after imposing all checks."""
        b = self.model.bound(beta)
        hit = []
        for i in indices:
            if type(i) is not int or not 1 <= i <= len(self.tiles):
                raise ValueError('unknown tile')
            spans = self.model.sections(b, self.tiles[i-1].box)
            if spans is not None:
                hit.append(spans)
        if not hit:
            return None
        return tuple(merge(t for intervals in group for t in intervals)
                     for group in zip(*hit, strict=True))

    def at(self, beta) -> Audit:
        """Recompute each occupied tile and give a simultaneous witness."""
        b = self.model.bound(beta)
        bands = self.model.at(b)
        pieces = []
        for i, tile in enumerate(self.tiles, 1):
            hits = simplify((restrict(q, tile.box) for q in bands), M)
            if not hits:
                continue
            m, p = point(hits[0])
            if self.target and decisions(*self.target.at(m, p)) != tile.masks:
                raise ArithmeticError('forward record disagrees with the target tile')
            pieces.append(Piece(i, tile.masks, m, p, self.model.realize(m, p, b)))
        stage, = (s for s in self.stages if contains(s.span, b))
        if stage.tiles != tuple(t.tile for t in pieces) or stage.union != _union(t.masks for t in pieces):
            raise ArithmeticError('fixed β and projected thresholds disagree')
        return Audit(bands, tuple(pieces), stage, self.target is None)


def analyze(model: Calibration, target: Target | None = None) -> Analysis:
    if target is not None and not isinstance(target, Target):
        raise ValueError('expected a target report')
    tiles = target.tiles() if target else (Tile(SQUARE, None),)
    cuts = tuple(model.first(t.box) for t in tiles)
    stages = tuple(_timeline(tiles, cuts, model.maximum))
    return Analysis('separate' if model.separate else 'shared', model, target, tiles, cuts, stages)


def compare(pairs, kappa, rho, readings=None, epsilon=0, target=None, *, edges=None):
    """The same record and ε₀ in both interpretations, for the full range of β."""
    pairs = tuple(pairs)
    values = None if readings is None else tuple(readings)
    out = {mode: analyze(calibrate(pairs, kappa, rho, values, epsilon,
                                  edges=edges, separate=mode == 'separate'), target)
           for mode in MODES}
    for a, b in zip(*(x.cuts for x in out.values()), strict=True):
        if _key(a) < _key(b) or bool(a and a.admits(0)) != bool(b and b.admits(0)):
            raise ArithmeticError('separate correction relaxation or β=0 recovery failed')
    return out
