"""R432. Intersect the fixed-band calibration with one actual R431 report."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple

from .ring_lag_edges import COUNTS, reading, validate
from .ring_lag_edges_inverse import edge_partition
from .ring_lag_edges_regions import decisions
from .ring_lag_report_regions import Masks
from .ring_lag_steps import NEG, UNRESOLVED, Region, Regions, bounds, calibrate, realize

MODES = ('paired', 'separate', 'bounds', 'closed')
EdgePair = tuple[F, F]


@dataclass(frozen=True)
class Target:
    """A common shift interval and one report, with lengths in µm."""
    a: F
    b: F
    nu: F
    direction: str
    ell: F
    eta: F

    def __post_init__(self):
        validate(self.a, self.b, self.nu, 0, 0, self.direction, self.eta)
        reading(self.ell)

    def at(self, m, p):
        return self.a, self.b, self.nu, m, p, self.direction, self.ell, self.eta

    def tiles(self):
        return edge_partition(self.a, self.b, self.nu, self.direction, self.ell, self.eta)


class Piece(NamedTuple):
    zone: Region
    masks: Masks | None


class Audit(NamedTuple):
    zones: Regions
    pieces: tuple[Piece, ...]
    union: Masks | None
    joint: EdgePair | None

    @property
    def state(self):
        if not self.zones:
            return 'impossible history'
        return 'impossible target' if self.union is None else 'possible'


def combine(direction: str, points: list[EdgePair]) -> EdgePair:
    """One actual edge pair giving the full union, without taking unattained limits."""
    if direction == UNRESOLVED:
        return max(m for m, _ in points), max(p for _, p in points)
    # A resolved report depends on one edge only. Keep its partner unchanged.
    axis = 0 if direction == NEG else 1
    return min(points, key=lambda point: point[axis])


def evaluate(zones: Regions, target: Target) -> Audit:
    """Disjoint answers *within* the calibrated set. Keep infeasible targets visible."""
    pieces = tuple(Piece(cut, masks)
                   for z, (box, masks) in product(zones, target.tiles())
                   if (cut := z.meet(Region(*box))))
    feasible = [(z.point(), masks) for z, masks in pieces if masks is not None]
    if not feasible:
        return Audit(zones, pieces, None, None)

    union = tuple(tuple(sorted({n for _, masks in feasible for n in masks[i]}))
                  for i in range(len(COUNTS)))
    joint = combine(target.direction, [point for point, _ in feasible])
    # Test membership and read the report forward independently of the inverse tiles.
    if ([mask for z, mask in pieces if z.admits(*joint)] != [union]
            or decisions(*target.at(*joint)) != union):
        raise ArithmeticError('no single calibrated pair realizes the order union')
    return Audit(zones, pieces, union, joint)


def compare(steps, target: Target, *, edges=None) -> dict[str, Audit]:
    """Contrast splitting steps with forgetting the relation between calibrated edges."""
    steps = tuple(steps)
    zones = calibrate(steps, edges=edges)
    alternatives = dict(paired=zones, separate=calibrate(steps, edges=edges, separate=True),
                        bounds=bounds(zones), closed=bounds(zones, close=True))
    results = {mode: evaluate(z, target) for mode, z in alternatives.items()}
    for mode in ('paired', 'separate'):
        point = results[mode].joint
        if point is not None:
            realize(steps, *point, separate=mode == 'separate')
    full = results['paired'].union
    if results['bounds'].union != full:
        raise ArithmeticError('sharp marginal limits changed the union')
    if full is not None:
        for mode in ('separate', 'closed'):
            larger = results[mode].union
            if larger is None or any(not set(x) <= set(y) for x, y in zip(full, larger, strict=True)):
                raise ArithmeticError('lost an order in the relaxed comparison')
    return results
