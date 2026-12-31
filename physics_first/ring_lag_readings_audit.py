"""R436. Audit a target with its zero readings or with only a motion bound.

All three comparisons that discard readings first require an actual
feasible calibration. No inference from an empty set of histories.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache

from . import ring_lag_readings_bounds as bounds
from . import ring_lag_sequence as ordered
from . import ring_lag_sequence_audit as previous
from .ring_lag_arc import Onset
from .ring_lag_edges_inverse import Tile
from .ring_lag_edges_regions import decisions
from .ring_lag_mismatch import given
from .ring_lag_mismatch_audit import Slice, Target, _union, thresholds
from .ring_lag_readings import Calibration, calibrate
from .ring_lag_report import contains, merge
from .ring_lag_zero_audit import Piece
from .ring_lag_zero_constraints import M, Row, collect, point, restrict, simplify

MODES = ('readings', 'sharp', 'closed', 'intervals')


def _ordered(model):
    edges = None if model.box == ordered.SQUARE else (model.box.minus.lo, model.box.plus.lo)
    return ordered.calibrate(model.pairs, model.kappa, model.rho, edges=edges)


def _bands(model, bound):
    """The exact R435 limit from below, even for a strict row with zero left side."""
    if bound.attained:
        return model.at(bound.value)
    if bound.value <= 0:
        raise ArithmeticError('a nonnegative maximum cannot be strictly below zero')
    return simplify((collect(Row(i, j, c+d*bound.value, strict or d > 0)
                             for i, j, c, d, strict in region)
                     for region in model.regions), M)


def _realize(model, bound, m, p):
    delta = bound.value
    if not bound.attained:
        # At THIS band the first cap must lie strictly below the open end.
        cut = previous._entry(model, given((m, p)), None)
        if cut is None or cut.radius >= delta:
            raise ArithmeticError('missing a smaller change cap at this band')
        delta = (cut.radius+delta)/2
    return model.realize(m, p, delta)


@dataclass(frozen=True)
class Analysis:
    mode: str
    model: Calibration
    sequence: ordered.Calibration | None
    target: Target | None
    tiles: tuple[Tile, ...]
    cuts: tuple[Onset | None, ...]
    stages: tuple[Slice, ...]

    def thresholds(self, pool):
        return thresholds(self.stages, pool)

    def support(self, indices, error):
        """Individual positions for specified tiles, with the readings retained."""
        if self.mode != 'readings':
            raise ValueError('request original supports with the readings retained')
        e = self.model.error(error)
        hit = []
        for i in indices:
            if type(i) is not int or not 1 <= i <= len(self.tiles):
                raise ValueError('unknown tile')
            spans = self.model.sections(e, self.tiles[i-1].box)
            if spans is not None:
                hit.append(spans)
        if not hit:
            return None
        return tuple(merge(t for intervals in group for t in intervals)
                     for group in zip(*hit, strict=True))

    def cap(self, error) -> bounds.Peak | None:
        """Only a possible history can be summarized. Never condition on a target."""
        e = self.model.error(error)
        best = self.model.upper(e)
        if best and self.mode == 'intervals':
            return bounds.peak(self.model.independent, e)
        if best and self.mode == 'closed':
            return best._replace(attained=True)
        return best

    def at(self, error) -> previous.Audit:
        """Recompute bands and actual assignments independently of the tile onsets."""
        e = self.model.error(error)
        if self.mode == 'readings':
            bands = self.model.at(e)
        else:
            bound = self.cap(e)
            bands = _bands(self.sequence, bound) if bound else ()
        pieces = []
        for i, tile in enumerate(self.tiles, 1):
            hits = simplify((restrict(q, tile.box) for q in bands), M)
            if not hits:
                continue
            m, p = point(hits[0])
            if self.target and decisions(*self.target.at(m, p)) != tile.masks:
                raise ArithmeticError('forward record disagrees with the target tile')
            witness = (self.model.realize(m, p, e) if self.mode == 'readings' else
                       _realize(self.sequence, bound, m, p))
            pieces.append(Piece(i, tile.masks, m, p, witness))
        stage, = (s for s in self.stages if contains(s.span, e))
        if stage.tiles != tuple(t.tile for t in pieces) or stage.union != _union(t.masks for t in pieces):
            raise ArithmeticError('fixed error and projected thresholds disagree')
        return previous.Audit(bands, tuple(pieces), stage, self.target is None)


def analyze(model: Calibration, target: Target | None = None) -> Analysis:
    """Joint calibration and target. Keep the readings, including missing entries."""
    if target is not None and not isinstance(target, Target):
        raise ValueError('expected a target report')
    tiles = target.tiles() if target else (Tile(ordered.SQUARE, None),)
    cuts = tuple(model.first(t.box) for t in tiles)
    return Analysis('readings', model, None, target, tiles, cuts,
                    tuple(previous._timeline(tiles, cuts, model.maximum)))


@lru_cache(maxsize=4096)
def _entries(limits, required, maximum, start, close):
    def entry(cut):
        event = bounds.first(limits, cut, maximum, close=close)
        return max(start, event, key=previous._key)
    return tuple(map(entry, required))


def compare(pairs, kappa, rho, readings=None, target: Target | None = None, *, edges=None):
    """Compare four exact decisions on the entire range of ε."""
    model = calibrate(pairs, kappa, rho, readings, edges=edges)
    actual = analyze(model, target)
    sequence = _ordered(model)
    required = previous.analyze(sequence, target).cuts
    start = model.first()
    out = {'readings': actual}
    for mode in MODES[1:]:
        limits = model.independent if mode == 'intervals' else model.limits
        cuts = _entries(limits, required, model.maximum, start, mode == 'closed')
        stages = tuple(previous._timeline(actual.tiles, cuts, model.maximum))
        out[mode] = Analysis(mode, model, sequence, target, actual.tiles, cuts, stages)
    for row in zip(*(a.cuts for a in out.values()), strict=True):
        if list(row) != sorted(row, key=previous._key, reverse=True):
            raise ArithmeticError('discarding information lost a tile')
    return out
