"""R433 independent finite grids for the calibration checks.

Eight ticks between input levels, even ticks for m,p and every
tick for the two displacements. All bounds here are integral
numbers of input spacings. Use separate absolute-mark cuts for
a target between levels. No calibration solver in this module.
"""
from fractions import Fraction as F
from functools import cache, lru_cache
from itertools import product

from tests import ring_lag_mismatch_oracle as proof

raw = proof.raw
H = proof.H


@cache
def lattice(n):
    return tuple(product(range(0, 8*n+1, 2), repeat=2))


@cache
def directions(n):
    """At each edge pair, store one bit per possible true magnitude."""
    h = 8*n
    out = []
    for i, (m, p) in enumerate(lattice(n)):
        rows = [[0]*3 for _ in range(2)]
        for x in range(h+1):
            for row, t in zip(rows, (x if x < h else -h, -x), strict=True):
                row[1+(t > p)-(t < -m)] |= 1 << x
        out.append((1 << i, tuple((3*j+k, u, v) for j, u in enumerate(rows[0]) if u
                                   for k, v in enumerate(rows[1]) if v)))
    return tuple(out)


@lru_cache(maxsize=65536)
def nearest(x, y):
    """First whole spacing within reach, by direct dilation of true positions."""
    num = 0
    while not x & y:
        # The consecutive dilation radii sum to eight ticks with no missed positions.
        for i in (1, 2, 4, 1):
            x |= (x << i) | (x >> i)
        num += 1
    return num


@lru_cache(maxsize=4096)
def masks(n, pos, neg):
    """Map every (bound, direction pair) to the full bitmap of possible edges."""
    changes = [[0]*9 for _ in range(n+1)]
    for bit, options in directions(n):
        for i, u, v in options:
            if u & pos and v & neg:
                changes[nearest(u & pos, v & neg)][i] |= bit
    for before, after in zip(changes, changes[1:]):
        for j in range(9):
            after[j] |= before[j]
    return tuple(map(tuple, changes))


def table(n, fields):
    a, b, c, r, d, t = fields
    xs = range(a, b+1)
    pos = sum(1 << x for x in xs if min(abs(x-c), 16*n-abs(x-c)) <= r)
    neg = sum(1 << x for x in xs if min(abs(x+d), 16*n-abs(x+d)) <= t)
    return masks(n, pos, neg)


@cache
def axis_mask(n, index, s):
    a, b, l, r = s
    lo, hi = 20*n*a, 20*n*b
    if not (0 <= lo <= hi <= 8*n and lo % 8 == hi % 8 == 0):
        raise ValueError('unexpected grid cut', n, s)
    span = int(lo), int(hi), l, r
    return sum(1 << i for i, pt in enumerate(lattice(n)) if raw.inside(span, pt[index]))


@cache
def diagonals(n, k, mp, pm):
    gap = 20*n*k
    if not 0 <= gap <= 8*n or gap % 8:
        raise ValueError('unexpected gap')
    return sum(1 << i for i, (m, p) in enumerate(lattice(n))
               if (not mp or m-p < gap) and (not pm or p-m < gap))


def bitmap(n, z):
    return axis_mask(n, 0, z[0]) & axis_mask(n, 1, z[1]) & diagonals(n, *z[2:])


def union(n, k, regions):
    answer = 0
    for z in regions:
        bits = bitmap(n, z)
        if not bits or bits & answer or z[2] != k:
            raise ValueError('empty, overlapping or wrong bound', z)
        answer |= bits
    return answer


def axis_range(n, indices):
    """Read the projection from integer contacts and intervening probes."""
    lo, hi = min(indices), max(indices)
    return (F(lo//8*8, 20*n), F(-(-hi//8)*8, 20*n), lo % 8 == 0, hi % 8 == 0)


@lru_cache(maxsize=32768)
def projections(n, bits):
    actual = (pt for i, pt in enumerate(lattice(n)) if bits & (1 << i))
    return tuple(axis_range(n, v) for v in zip(*actual, strict=True))


class Refined:
    """Lift an independently computed history bitmap to the absolute target cuts."""

    def __init__(self, n, k, target):
        # A cell fixes the two interval ranks and signs against both diagonals.
        def rank(x):
            j = x*n/H
            return 2*int(j)+int(j.denominator != 1)

        def locate(m, p):
            return (rank(m), rank(p), (m-p > k)-(m-p < k), (p-m > k)-(p-m < k))

        def positions():
            for i, (m, p) in enumerate(lattice(n)):
                yield locate(F(m, 20*n), F(p, 20*n)), 1 << i

        lookup = dict(positions())
        nodes = {H*i/n for i in range(n+1)} | raw.target_cuts(target)
        self.cuts, self.points = proof.probes((), k, target, nodes)
        self.answers = {}
        self.axes = {}
        self.k = k
        self.above = self.below = 0
        groups = dict.fromkeys(lookup.values(), 0)
        for i, (m, p) in enumerate(self.points):
            bit = 1 << i
            if m-p < k:
                self.below |= bit
            if p-m < k:
                self.above |= bit
            groups[lookup[locate(m, p)]] |= bit
            answer = raw.truth(target, m, p)
            self.answers[answer] = self.answers.get(answer, 0) | bit
        self.areas = {raw.decode(x): bits for x, bits in self.answers.items()}
        if not all(groups.values()):
            raise ValueError('lost cell in refinement')
        self.groups = tuple(groups.items())

    def lift(self, original):
        return sum(v for b, v in self.groups if b & original)

    def bitmap(self, z):
        if z[2] != self.k:
            raise ValueError('wrong mismatch bound')
        result = (1 << len(self.points))-1
        if z[3]:
            result &= self.below
        if z[4]:
            result &= self.above
        for i, span in enumerate(z[:2]):
            if span[0] not in self.cuts or span[1] not in self.cuts:
                raise ValueError('unknown target cut', z)
            if (i, span) not in self.axes:
                self.axes[i, span] = sum(1 << j for j, pt in enumerate(self.points)
                                         if raw.inside(span, pt[i]))
            result &= self.axes[i, span]
        if not result:
            raise ValueError('empty region', z)
        return result
