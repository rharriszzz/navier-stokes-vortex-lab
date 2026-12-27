"""R421. Signs of the common center offset s and the far minus facing lag λ.

Solve the mark intervals exactly in µm. For each explanation first
eliminate its facing and far phases, then its shift. The remaining
bounds on ρ, ν and ρ+ν are all strict. See r421/REPLAY.md.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from .ring_baseline import fields
from .ring_coupling import FINE, Layout, Witness, check, differences
from .ring_lag import directions, horizontal_pairs, patterns

SIGNS = ('hidden', 'reported', 'negative', 'zero', 'positive')
REPORTS = tuple(product(SIGNS, repeat=2))
TARGETS = tuple(a+b for a, b in product('ABC', repeat=2))


def validate(d, radius, lag, kept, gaps, horizontal, shift_sign, lag_sign):
    check(d, radius, lag, kept, gaps, horizontal)
    if shift_sign not in SIGNS or lag_sign not in SIGNS:
        raise ValueError('unknown sign information')


def sign(value):
    return 'positive' if value > 0 else 'negative' if value < 0 else 'zero'


def agrees(choice, first, second):
    """A hidden sign may differ. A reported sign must be the same."""
    if choice not in SIGNS:
        raise ValueError('unknown sign information')
    return choice == 'hidden' or (sign(first) == sign(second)
                                  and choice in ('reported', sign(first)))


class Bounds(NamedTuple):
    """Three strict lower bounds. The last can cut across the allowance square."""
    radius: F
    lag: F
    total: F

    def admits(self, radius, lag):
        return radius > self.radius and lag > self.lag and radius+lag > self.total

    def joint(self, other):
        return Bounds(max(self.radius, other.radius), max(self.lag, other.lag),
                      max(self.total, other.total))


class Placement(NamedTuple):
    """A nonempty branch for one drawing pair, with phases in increasing lag order."""
    jumps: tuple[int, int]
    shift_sign: int
    lag_sign: int
    wrap: F
    first: tuple[F, F]
    second: tuple[F, F]
    target_first: tuple[F, F]
    target_second: tuple[F, F]
    lower: F
    upper: F
    slack: F
    bounds: Bounds

    def realize(self, d, radius, lag):
        # Pick interior points in reverse elimination order.
        lo = max(self.lower, self.bounds.total-lag)
        hi = min(self.upper, self.slack+lag, radius)
        if lo >= hi or not self.bounds.admits(radius, lag):
            raise ValueError('infeasible shift')
        s = self.shift_sign*(lo+hi)/2

        def overlap(cell, target):
            return max(cell[0], target[0]-s), min(cell[1], target[1]-s)

        a, b = overlap(self.first, self.target_first)
        e, f = overlap(self.second, self.target_second)
        step = (max(self.wrap, e-b) + min(self.wrap+lag, f-a))/2
        p = (max(a, e-step)+min(b, f-step))/2
        q = p+step
        if not (a < p < b and e < q < f and self.wrap < step < self.wrap+lag):
            raise ArithmeticError('phase construction')
        if self.lag_sign < 0:
            p, q = q, p
        return Layout(p % d, q % d, s, self.lag_sign*(step-self.wrap))


@lru_cache(maxsize=2048)
def placements(d: F, source: str, target: str):
    """All sign, jump and wrap choices feasible somewhere within half steps.

    The two possible orders of the phases reduce both signs to
    K < q-p < K+ν. The open difference interval allows the upper
    endpoint to be avoided even at a half step.
    """
    h = d/2
    c = h-(1-d)
    cells = {'B': (-h, -c), 'A': (-c, c), 'C': (c, h), '-': (-h, h)}
    result = []
    for sx, sy in product((-1, 1), repeat=2):
        i, j = (0, 1) if sy > 0 else (1, 0)
        first, second = cells[source[i]], cells[source[j]]
        a, b = first
        e, f = second
        for jumps in product((0, sx), repeat=2):
            u, v = (t+d*jumps[i] for t in cells[target[i]])
            g, l = (t+d*jumps[j] for t in cells[target[j]])
            for k in (F(0), -d):
                # Nonempty intersections for p, q and q-p give the
                # shift-independent rows and max(A,B-ν) < s < min(C,D+ν).
                if max(a-f, u-l)+k >= 0:
                    continue
                lag_min = max(e-b, g-v)-k
                A, B = max(u-b, g-f, u-f+k), g-b-k
                C, D = min(v-a, l-e, l-a-k), v-e+k
                if sx < 0:
                    A, B, C, D = -C, -D, -A, -B
                A = max(A, F(0))
                if A >= C:
                    continue
                bounds = Bounds(A, max(F(0), lag_min, B-C, A-D, (B-D)/2), B)
                if bounds.admits(h, h):
                    result.append(Placement(jumps, sx, sy, k, first, second, (u, v), (g, l),
                                            A, C, D, bounds))
    return tuple(result)


class Branch(NamedTuple):
    bounds: Bounds
    first: Placement
    second: Placement

    def matches(self, shift_sign, lag_sign):
        return (agrees(shift_sign, self.first.shift_sign, self.second.shift_sign)
                and agrees(lag_sign, self.first.lag_sign, self.second.lag_sign))


@lru_cache(maxsize=512)
def branches(pair, d: F, kept, gaps):
    """Match the four movements, the selected starts and optional reference gaps."""
    found = {}
    for z in patterns(pair):
        df, db = differences(pair, z)
        for target in TARGETS if gaps else ('--',):
            for a, b in product(placements(d, z[:2], target), placements(d, z[2:], target)):
                offset = (df+a.jumps[0]-b.jumps[0], db+a.jumps[1]-b.jumps[1])
                if any(fields(offset, kept)):
                    continue
                need = a.bounds.joint(b.bounds)
                key = (need, a.shift_sign, b.shift_sign, a.lag_sign, b.lag_sign)
                found.setdefault(key, Branch(need, a, b))
    return tuple(found.values())


@lru_cache(maxsize=2048)
def choices(pair, d: F, kept, gaps, shift_sign, lag_sign):
    """Keep one construction per distinct region for this reporting choice."""
    if not FINE < d < 1 or 'zero' in (shift_sign, lag_sign) or not directions(pair):
        return ()
    found = {}
    for branch in branches(pair, d, kept, gaps):
        if branch.matches(shift_sign, lag_sign):
            found.setdefault(branch.bounds, branch)
    return tuple(found.values())


def possible(pair, d, radius, lag, kept='difference', gaps=False, horizontal='hidden',
             shift_sign='hidden', lag_sign='hidden') -> Witness | None:
    """Construct a conflict under the selected signs, or prove no branch admits it."""
    validate(d, radius, lag, kept, gaps, horizontal, shift_sign, lag_sign)
    if not radius or not lag:
        return None
    d, radius, lag = F(d), F(radius), F(lag)
    for branch in choices(pair, d, kept, gaps, shift_sign, lag_sign):
        if branch.bounds.admits(radius, lag):
            xs = horizontal_pairs(pair)
            if not xs or (horizontal == 'known' and 'AA' not in xs):
                return None
            x = 'AA' if horizontal == 'known' else xs[0]
            return Witness(x, branch.first.realize(d, radius, lag),
                           branch.second.realize(d, radius, lag))
    return None
