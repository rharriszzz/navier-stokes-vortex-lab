"""R403. Compare both signed outline movements in the original flight frame.

Projection(x,z) is (x + z√3)/2 µm. Keep h at the R402 scale h12 = 12h.
A coordinate error at the same numerical value has scale 24, since its
allowance is h/2. A common integer divisor allows arbitrary interior errors.
"""
from dataclasses import dataclass
from functools import lru_cache

from .ring_contact import Record, scaled
from .ring_outline_geometry import OFFSETS
from .ring_radius import require
from .ring_separation import Projection, ZERO


POSITIONS = tuple(Projection(*xy) for xy in OFFSETS) * 2  # u0…u4, v0…v4


def indices(t: int) -> tuple[int, int]:
    f, b = divmod(t, 5)
    return f, b+5


def combine(c, values=POSITIONS) -> Projection:
    """Exact dot product with integral coefficients."""
    x = z = 0
    for k, p in zip(c, values, strict=True):
        x += k*p.x
        z += k*p.z
    return Projection(x, z)


@dataclass(frozen=True)
class Assignment:
    """Each error is (x + z√3)/(48 divisor) µm. No implicit rounding."""

    errors: tuple[Projection, ...]
    divisor: int = 1

    def __post_init__(self):
        require(len(self.errors) == 10 and type(self.divisor) is int and self.divisor > 0,
                'invalid assignment size or scale')

    def check(self, problem: str, h12: Projection):
        require(problem in ('pairs', 'original'), 'unknown reference')
        require(problem == 'pairs' or self.errors[0] == self.errors[5], 'changed original spacing')
        require(max(map(abs, self.errors)) <= scaled(h12, self.divisor), 'outside coordinate box')

    def read(self, record: Record) -> tuple[Projection, Projection]:
        """Both movements at scale 24*divisor. Also evaluate R402 separately."""
        a, b = indices(record.first), indices(record.second)
        k = 24*self.divisor
        e = self.errors
        f, v = (scaled(POSITIONS[j]-POSITIONS[i], k) - (e[i]-e[j])
                for i, j in zip(a, b, strict=True))
        before, after = (e[i]-e[j] for i, j in (a, b))
        require(f-v == scaled(record.change, k) - (before-after), 'spacing identity')
        return f, v


@dataclass(frozen=True)
class Section:
    row: tuple[int, ...]
    gap: Projection
    weight: int
    h12: Projection


def section(a: Record, b: Record, side: int, s: int) -> Section:
    c = [0]*10
    for t, factor in ((a.first,-1), (a.second,1), (b.first,s), (b.second,-s)):
        c[indices(t)[side]] += factor
    gap, w = combine(c), sum(map(abs, c))
    require(sum(c) == 0 and w in (0, 2, 4), 'invalid section weight')
    return Section(tuple(c), gap, w, scaled(abs(gap), 24//w) if w else ZERO)


@dataclass(frozen=True)
class Contact:
    orientation: str
    facing: Section
    far: Section
    h12: Projection
    point: Assignment

    @property
    def binding(self):
        if self.h12 > max(self.facing.h12, self.far.h12):
            return 'origin'
        if self.facing.h12 == self.far.h12:
            return 'both'
        return 'facing' if self.h12 == self.facing.h12 else 'far'

    def equations(self, problem):
        for side in (self.facing, self.far):
            c = list(side.row)
            if problem == 'original':
                c[0] += c[5]
                c[5] = 0
            yield tuple(c)

    def common(self, a: Record, b: Record, point: Assignment):
        left = point.read(a)
        right = point.read(b)
        require(left == (right if self.orientation == 'same' else tuple(-p for p in right)),
                'different recorded movements')
        return left


def original(a: Record, b: Record):
    """Equal ends and the shared zero form components of equal recorded positions."""
    require(a.first == b.first == 0, 'original must be first')
    groups = [{0, 5}]
    for i, j in zip(indices(a.second), indices(b.second), strict=True):
        if i == j:
            continue
        if i in groups[0] or j in groups[0]:
            groups[0].update((i, j))
        else:
            groups.append({i, j})
    bound = ZERO
    errors = [ZERO]*10
    for group in groups:
        values = [POSITIONS[i] for i in group]
        lo, hi = min(values), max(values)
        bound = max(bound, scaled(hi-lo, 12))
        # Put the common recorded position halfway between the extreme centers.
        for i in group:
            errors[i] = scaled((lo-POSITIONS[i]) - (POSITIONS[i]-hi), 12)
    return bound, Assignment(tuple(errors))


@lru_cache(maxsize=8192)
def contact(problem: str, a: Record, b: Record, orientation: str) -> Contact:
    """First equality for a fixed order. Never force the slack side to its corners."""
    require(problem in ('pairs', 'original'), 'unknown reference')
    require(orientation == 'same' or (problem == 'pairs' and orientation == 'both'),
            'invalid order')
    s = 1 if orientation == 'same' else -1
    f, v = (section(a, b, side, s) for side in (0, 1))
    if problem == 'pairs':
        h12 = max(f.h12, v.h12)
        errors = [ZERO]*10
        for part in (f, v):
            for i, c in enumerate(part.row):
                if c:
                    errors[i] = scaled(part.h12, -part.gap.sign*(1 if c > 0 else -1))
        point = Assignment(tuple(errors))
    else:
        h12, point = original(a, b)
        require(h12 >= max(f.h12, v.h12), 'invalid common origin')
    hit = Contact(orientation, f, v, h12, point)
    point.check(problem, h12)
    hit.common(a, b, point)
    return hit
