"""R420. Different local mark phases with the same reference shift on both sides.

All offsets and bounds are exact lengths in µm. The construction covers
the seven R419 direction matches, including both orders already selected.
See docs/physics-first/r420/REPLAY.md for necessity and sufficiency.
"""
from fractions import Fraction as F
from functools import cache
from itertools import pairwise, product
from typing import NamedTuple

from .ring_alignment import FINE, HORIZONTAL, validate
from .ring_baseline import fields
from .ring_components import Axis
from .ring_lag import PATTERNS, directions, horizontal_pairs, patterns, record

KEPT = ('difference', 'both')
SELECTIONS = tuple(product(KEPT, (False, True)))
ONE = ('BABC', 'ACBC')
TWO = ('AAAC', 'AABA', 'AABC')
LETTERS = {v: k for k, v in PATTERNS.items()}


class Bounds(NamedTuple):
    """A conflict needs strictly more than each of these two lengths."""
    radius: F
    lag: F


class Layout(NamedTuple):
    facing: F
    far: F
    shift: F       # reference mark at -s, where shift = s
    lag: F         # far phase minus facing phase, wrapped to [-δ/2, δ/2)


class Reading(NamedTuple):
    x: F
    z: str
    jumps: tuple[int, int]
    targets: str
    gaps: tuple[int, int, int, int]
    steps: tuple[int, ...]
    start: tuple[int, int]
    end: tuple[int, int]

    def saved(self, kept, gaps, reverse=False):
        steps = tuple(-s for s in self.steps) if reverse else self.steps
        return steps, fields(self.end if reverse else self.start, kept), self.gaps if gaps else ()


class Witness(NamedTuple):
    x: str
    a: Layout
    b: Layout


def check(d, radius=0, lag=0, kept='difference', gaps=False, horizontal='hidden'):
    validate(d)
    if (type(radius) not in (F, int) or type(lag) not in (F, int)
            or not 0 <= radius <= F(d)/2 or not 0 <= lag <= F(d)/2):
        raise ValueError('expected exact 0 ≤ ρ, ν ≤ δ/2')
    if kept not in KEPT or type(gaps) is not bool or horizontal not in HORIZONTAL:
        raise ValueError('unknown retained observation')


def differences(pair, z):
    """Initial facing and far count differences a minus b with exact centers."""
    i, j, k, l = pair
    a, b = record(i, j, 'A', z[:2]), record(k, l, 'A', z[2:])
    return tuple(u-v for u, v in zip(a.start, b.start, strict=True))


@cache
def template(pair):
    """Select constructive cells only after rechecking all exact-center deficits."""
    if not directions(pair):
        return None
    options = {z: differences(pair, z) for z in patterns(pair)}
    if not options:
        return None
    need = {b-f for f, b in options.values()}
    if need == {1}:
        choices = [z for z in ONE if z in options]
    elif 2 in need and need <= {2, 3}:
        choices = [z for z in TWO if options.get(z) == (-1, 1)]
    else:
        raise ValueError('outside the R419 movement inventory')
    if len(choices) != 1:
        raise ValueError('no unique R419 construction')
    return choices[0]


def limits(pair, d, kept='difference', gaps=False, horizontal='hidden'):
    """Return both strict lower bounds, or None if the square of allowances is empty."""
    check(d, kept=kept, gaps=gaps, horizontal=horizontal)
    if not FINE < d < 1:
        return None
    key = template(pair)
    if not key or (horizontal == 'known' and 'AA' not in horizontal_pairs(pair)):
        return None
    if key in ONE:
        return Bounds(F(0), F(0))
    w = 1-d
    if not gaps:
        return Bounds(w, F(0))
    return Bounds(2*w, 2*w) if 2*w < d/2 else None


def pieces(d, gaps, axis):
    """Closed singletons and intervening open intervals. Sample at midpoints."""
    check(d, gaps=gaps)
    if axis not in ('radius', 'lag'):
        raise ValueError('expected radius or lag')
    h = F(d)/2
    cuts = {F(0), h}
    level = 2*(1-d) if gaps else 1-d if axis == 'radius' else F(0)
    if 0 < level < h:
        cuts.add(level)
    for left, right in pairwise(sorted(cuts)):
        yield left, left, left
        yield left, right, (left+right)/2
    yield h, h, h


def _layouts(key, d, radius, lag, gaps):
    """Interior witnesses, including for arbitrarily small positive excess."""
    h, w = d/2, 1-d
    a = h-w

    def place(p, q, s):
        return Layout(p % d, q % d, s, (q-p+h) % d-h)

    if key in ONE:
        e = min(w/4, a/4, radius/2, lag/2)
        if key == 'BABC':
            return place(-a-e, -a+e, -2*e), place(-h+e, h-e, 2*e)
        return place(a-e, a+e, 2*e), place(-h+e, h-e, -2*e)

    if not gaps:
        e = min(w/4, a/4, (radius-w)/2, lag/2)
        if key == 'AABA':
            return place(-a+3*e, -a+e, -w-2*e), place(-h+e, -h+3*e, -2*e)
        first = place(a-e, a-3*e, w+2*e)
        other = h-3*e if key == 'AAAC' else -h+e
        return first, place(other, h-e, 2*e)

    e = min(w/4, a/4, (d-4*w)/4, (radius-2*w)/2, (lag-2*w)/4)
    s = 2*w+2*e
    first = place(a-e, a-2*w-3*e, s)
    other = a-2*w-3*e if key == 'AAAC' else -a-e
    far = a-e if key == 'AABA' else a+e
    return first, place(other, far, s)


def possible(pair, d, radius, lag, kept='difference', gaps=False, horizontal='hidden'):
    check(d, radius, lag, kept, gaps, horizontal)
    need = limits(pair, d, kept, gaps, horizontal)
    if not need or radius <= need.radius or lag <= need.lag:
        return None
    x = 'AA' if horizontal == 'known' else horizontal_pairs(pair)[0]
    return Witness(x, *_layouts(template(pair), F(d), F(radius), F(lag), gaps))


def read(i, j, d, x, layout):
    """Mark the two centers and their four reference gaps before redrawing."""
    px = PATTERNS[x].sample(d)
    cells, targets, jumps, gaps = [], [], [], []
    for p in (layout.facing, layout.far):
        cells.append(LETTERS[Axis.at(d, p)])
        target = Axis.at(d, (p+layout.shift) % d)
        targets.append(LETTERS[target])
        gaps.extend((target.negative, target.positive))
        jumps.append((d/2-p)//d - (d/2-p-layout.shift)//d)
    z = ''.join(cells)
    r = record(i, j, x, z)

    def correct(counts):
        return tuple(t+n for t, n in zip(counts, jumps, strict=True))

    return Reading(px, z, tuple(jumps), ''.join(targets), tuple(gaps), r.steps,
                   correct(r.start), correct(r.end))
