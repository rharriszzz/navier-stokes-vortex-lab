"""R422. Which readings from the two pairs of 1 µm gaps must agree?

Use the R421 phase elimination for each explanation separately. Match
starts and center directions, then compare *only* the chosen answers on
each side. All lengths in µm are integers or exact fractions.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import product

from .ring_coupling import FINE, Layout, Reading, Witness, check, differences
from .ring_hidden import PATTERNS
from .ring_lag import directions, horizontal_pairs, patterns
from .ring_signs import TARGETS, Branch, placements, sign

MODES = ('none', 'lower', 'upper', 'equal', 'both')
CHOICES = tuple(product(MODES, repeat=2))
SIGNS = ('reported', 'negative', 'zero', 'positive')
SELECTIONS = tuple(product(CHOICES, SIGNS))


def validate(d, radius, lag, facing, far, shift_sign, horizontal):
    check(d, radius, lag, 'both', False, horizontal)
    if facing not in MODES or far not in MODES:
        raise ValueError('unknown reference reading')
    if shift_sign not in SIGNS:
        raise ValueError('expected a reported center direction')


def answer(counts: tuple[int, int], mode: str) -> str:
    """Keep a yes/no answer distinct from a count, including when printed."""
    lo, hi = counts
    if mode == 'none':
        return ''
    if mode == 'lower':
        return str(lo)
    if mode == 'upper':
        return str(hi)
    if mode == 'equal':
        return 'yes' if lo == hi else 'no'
    if mode == 'both':
        return f'{lo} {hi}'
    raise ValueError('unknown reference reading')


def cost(facing: str, far: str) -> tuple[int, int]:
    """Number of counts and number of equality answers retained."""
    if (facing, far) not in CHOICES:
        raise ValueError('unknown reference reading')
    counts = sum(2 if m == 'both' else int(m in ('lower', 'upper')) for m in (facing, far))
    return counts, (facing, far).count('equal')


def saved(reading: Reading, layout: Layout, facing: str, far: str, reverse=False):
    """The observable record. No unreported offset, jump or mark enters it."""
    steps, start, _ = reading.saved('both', False, reverse)
    return (steps, start, sign(layout.shift), answer(reading.gaps[:2], facing),
            answer(reading.gaps[2:], far))


@cache
def compatible(first: str, second: str):
    """All fixed choices under which these two target cell pairs agree."""
    choices = []
    for a, b in zip(first, second, strict=True):
        u, v = PATTERNS[a], PATTERNS[b]
        choices.append([m for m in MODES if answer((u.negative, u.positive), m)
                        == answer((v.negative, v.positive), m)])
    return tuple(product(*choices))


@lru_cache(maxsize=512)
def by_jump(d: F, source: str):
    """Group feasible placements by the sign of s and both starting corrections."""
    options = defaultdict(list)
    for target in TARGETS:
        for t in placements(d, source, target):
            options[t.shift_sign, t.jumps].append((target, t))
    return dict(options)


@lru_cache(maxsize=256)
def branches(pair, d: F):
    """Join explanations on both corrected starts and on a common direction.

    Keep targets distinct until their saved answers have been compared.
    Equal allowance regions then need only one representative per selection.
    """
    found = defaultdict(dict)
    for z in patterns(pair):
        df, db = differences(pair, z)
        second = by_jump(d, z[2:])
        for (sx, (jf, jb)), first in by_jump(d, z[:2]).items():
            # The second jump must cancel the first start minus the second.
            other = second.get((sx, (jf+df, jb+db)), ())
            for (left, a), (right, b) in product(first, other):
                bound = a.bounds.joint(b.bounds)
                branch = Branch(bound, a, b)
                for choice in compatible(left, right):
                    found[choice, sign(sx)].setdefault(bound, branch)
                    found[choice, 'reported'].setdefault(bound, branch)
    return {k: tuple(v.values()) for k, v in found.items()}


def possible(pair, d, radius, lag, facing='none', far='none', shift_sign='reported',
             horizontal='hidden') -> Witness | None:
    """Construct a conflict for an R419 order or certify separation for this order."""
    validate(d, radius, lag, facing, far, shift_sign, horizontal)
    if not FINE < d < 1 or not radius or not lag or shift_sign == 'zero' or not directions(pair):
        return None
    xs = horizontal_pairs(pair)
    if not xs or (horizontal == 'known' and 'AA' not in xs):
        return None
    d, radius, lag = F(d), F(radius), F(lag)
    for branch in branches(pair, d).get(((facing, far), shift_sign), ()):
        if branch.bounds.admits(radius, lag):
            x = 'AA' if 'AA' in xs else xs[0]
            return Witness(x, branch.first.realize(d, radius, lag),
                           branch.second.realize(d, radius, lag))
    return None
