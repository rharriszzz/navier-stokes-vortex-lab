"""R415. An offset between the reference origin and the three outline levels.

Offsets are modulo the mark spacing, in µm. A positive s means the
reference reads the levels at phase φ+s when the outline phase is φ.
Both are fixed across drawings. No new velocity term enters the model.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product

from .ring_alignment import FAMILIES, FINE, STATES, validate
from .ring_anchors import REFERENCES, reference
from .ring_hidden import PATTERNS

FIELDS = (*REFERENCES, 'gaps')
MODES = ('fixed', 'common', 'separate')


def value(cell: str, field: str) -> str:
    """Kept reference reading. Lower count first for 'gaps'."""
    if field not in FIELDS or cell not in PATTERNS:
        raise ValueError('unknown reference field or cell')
    axis = PATTERNS[cell]
    if field == 'gaps':
        return f'{axis.negative}+{axis.positive}'
    if field == 'none':
        return '-'
    return str(reference(axis, field))


def changes(d: F) -> list[F]:
    """All differences of cell boundaries, seam included once."""
    validate(d)
    cuts = {F(0)}
    if FINE < d < 1:
        edges = [axis.arc(d)[1] for axis in PATTERNS.values()]
        cuts.update((a-b)%d for a,b in product(edges, repeat=2))
    return sorted(cuts)


def intervals(d: F):
    """Fixed shifts. Emit each endpoint separately from every open interval."""
    for lo, hi in pairwise([*changes(d), F(d)]):
        yield lo, lo, lo
        yield lo, hi, (lo+hi)/2


def bounds(d: F):
    """Bound on circular distance to zero, counted up to a half turn."""
    cuts = {F(0), F(d)/2, *(min(s,d-s) for s in changes(d))}
    last = F(0)
    for end in sorted(cuts):
        if end > last:
            yield last, end, (last+end)/2
        yield end, end, end
        last = end


def samples(d: F, radius: F):
    """Include every endpoint, even an allowed shift at the exact radius."""
    validate(d, e=radius)
    cuts = sorted({*changes(d), F(radius), d-radius, F(d)})
    for lo, hi in pairwise(cuts):
        for s in (lo, (lo+hi)/2):
            if min(s,d-s) <= radius:
                yield s


@dataclass(frozen=True)
class Reading:
    phase: F
    shift: F
    target: str

    def at_reference(self, d: F) -> F:
        return (self.phase+self.shift) % d


@lru_cache(maxsize=512)
def reach(d: F, s: F) -> dict[str, dict[str, Reading]]:
    """All source and target patterns with one witness per nonempty cell intersection."""
    validate(d, s)
    if not FINE < d < 1:
        return {}
    arcs = {key: axis.arc(d) for key,axis in PATTERNS.items()}
    out = {key: {} for key in arcs}
    for j, (lo, hi) in arcs.items():
        for k, (a, b) in arcs.items():
            for n in (0, 1):
                left, right = max(lo, a+n*d-s), min(hi, b+n*d-s)
                if left < right:
                    out[j][k] = Reading(((left+right)/2)%d, s, k)
                    break
    return out


def shared_readings(options, field):
    """For each required family return each common observed value and a witness."""
    result = {k:{} for k in FAMILIES}
    for family in result:
        for left, right in product(*(options[key].values() for key in family)):
            v = value(left.target, field)
            if v == value(right.target, field):
                result[family].setdefault(v, (left, right))
    return result


def solve(d: F, field: str, mode: str, amount: F):
    """For a fixed shift, or a bound on common or separately possible shifts."""
    if field not in FIELDS or mode not in MODES:
        raise ValueError('unknown field or shift mode')
    if mode == 'fixed':
        validate(d, amount)
    else:
        validate(d, e=amount)
    result = {k:{} for k in FAMILIES}
    if not FINE < d < 1:
        return result
    if mode == 'fixed':
        return shared_readings(reach(d, amount), field)
    pool = {key:{} for key in PATTERNS}
    for s in samples(d, amount):
        options = reach(d, s)
        if mode == 'common':
            for family, readings in shared_readings(options, field).items():
                for v, pair in readings.items():
                    result[family].setdefault(v, pair)
        else:
            for key, choices in options.items():
                for target, reading in choices.items():
                    pool[key].setdefault(target, reading)
    return shared_readings(pool, field) if mode == 'separate' else result


def state(result, observation=None) -> str:
    """A family survives if one common reading exists, or the given reading works."""
    active = tuple(k for k in FAMILIES if result[k] and
                   (observation is None or observation in result[k]))
    return next(s for s, members in STATES.items() if active == members)
