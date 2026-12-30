"""R433 independent checks on absolute marks and the original displacements.

Keep m, p and BOTH magnitudes of every pair as separate vertices.
No production calibration regions, κ event list or tile solver.
Distances are in µm. A threshold (value, strict) uses False for ≥.
"""
from collections import deque
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product

from tests import ring_lag_steps_oracle as raw

H = F(2, 5)
ZERO = F(0)
FULL = (ZERO, H, True, True)
SQUARE = (FULL, FULL)
ALWAYS = (ZERO, False)
NEVER = (F(1), False)
N, U, P = raw.DIRECTIONS


def admitted(cut, k):
    value, strict = cut
    return k > value or not strict and k == value


def normalize(cut):
    return cut if admitted(cut, H) else NEVER


def validate(steps, m, p, k, assignments):
    """Read the actual unrounded positions, testing the two offsets separately."""
    if not (0 <= m <= H and 0 <= p <= H and 0 <= k <= H):
        raise ValueError('invalid distances')
    for s, (x, y) in zip(steps, assignments, strict=True):
        if abs(x-y) > k:
            raise ValueError('difference exceeds bound', x, y, k)
        for offset, answer in ((x, s.forward), (-y, s.backward)):
            if not (s.lo <= abs(offset) <= s.hi and min(x, y) >= 0
                    and raw.direction(offset, m, p) == answer.direction
                    and raw.distance(offset, answer.ell) <= answer.eta):
                raise ValueError('inconsistent step', s, m, p, x, y)


def fixed(steps, m, p):
    """Infimum at a specified edge pair by direct one-dimensional distances."""
    required = ALWAYS
    for step in steps:
        a, b, _ = raw.x_sets(step, (m, p))
        best = NEVER
        for x, y in product(a, b):
            best = min(best, max(ALWAYS, (x[0]-y[1], not (x[2] and y[3])),
                                 (y[0]-x[1], not (y[2] and x[3]))))
        required = max(required, best)
    return normalize(required)


@lru_cache(maxsize=4096)
def components(step):
    """Clip each raw reading by direct circular tests. Split off the forward seam."""
    pos, neg, _ = raw.x_sets(step)
    a, b = step.forward.direction, step.backward.direction
    if b == P:
        return ()
    parts = []
    for (l, r, first, last), y in product(pos, neg):
        if l < H and a != N:
            parts.append(((1, a == P, b == N), (l, r, first, last and r < H), y))
        if r == H and last and a != P:
            parts.append(((0, a == N, b == N), (H, H, True, True), y))
    return tuple(parts)


@lru_cache(maxsize=1024)
def paths(directions):
    """Shortest walks with and without a strict edge, in numbers of κ bounds.

    Arc i → j of weight w means t[j] ≤ t[i] + w κ, strictly if marked.
    Vertices 0,1 are m,p. Each other pair of vertices gives x₊, x₋.
    """
    size = 2+2*len(directions)
    adj = [[] for _ in range(size)]

    def relation(i, j, resolved):
        if resolved:
            adj[j].append((i, 0, True))
        else:
            adj[i].append((j, 0, False))

    for i, (side, plus, minus) in enumerate(directions, 1):
        x, y = 2*i, 2*i+1
        relation(side, x, plus)
        relation(0, y, minus)
        adj[x].append((y, 1, False))
        adj[y].append((x, 1, False))
    out = []
    for start in range(size):
        todo = deque([(start, False)])
        costs = {(start, False): 0}
        while todo:
            node, strict = todo.popleft()
            for v, w, s in adj[node]:
                state = v, strict or s
                candidate = costs[node, strict]+w
                if state not in costs or candidate < costs[state]:
                    costs[state] = candidate
                    (todo.append if w else todo.appendleft)(state)
        for (dest, strict), length in costs.items():
            if start != dest or strict:
                out.append((start, dest, length, strict))
    return tuple(out)


def limit(diff, length, strict):
    if not length:
        return NEVER if diff > 0 or strict and diff == 0 else ALWAYS
    return (diff/length, strict) if diff >= 0 else ALWAYS


@lru_cache(maxsize=2048)
def prepare(steps):
    """Compile walks wholly inside the observations once per branch.

    Walks starting or ending at m or p also depend on the rectangle
    being tested. Keep these as obligations for the two external axes.
    """
    out = []
    for options in product(*(components(s) for s in steps)):
        directions = tuple(v for v, x, y in options)
        intervals = (*SQUARE, *(t for v, x, y in options for t in (x, y)))
        bound = ALWAYS
        pending = []
        for i, j, length, strict in paths(directions):
            if i == j:
                bound = max(bound, limit(ZERO, length, True))
            elif i < 2 or j < 2:
                pending.append((i, j, length, strict))
            else:
                upper, lower = intervals[i], intervals[j]
                test = limit(lower[0]-upper[1], length, strict or not upper[3] or not lower[2])
                bound = max(bound, test)
            if not admitted(bound, H):
                break
        else:
            out.append((bound, intervals[2:], tuple(pending)))
    return tuple(out)


def onset(steps, box=SQUARE):
    """Earliest feasible common κ on a nonempty edge rectangle. No scan in κ."""
    best = NEVER
    for bound, other, pending in prepare(steps):
        if bound >= best:
            continue
        intervals = (*box, *other)
        for i, j, n, strict in pending:
            upper, lower = intervals[i], intervals[j]
            test = limit(lower[0]-upper[1], n, strict or not upper[3] or not lower[2])
            bound = max(bound, test)
            if bound >= best:
                break
        else:
            best = bound
    return normalize(best)


def pin(m, p):
    return (m, m, True, True), (p, p, True, True)


def axis(levels):
    """Alternating singleton cuts and open cells."""
    for t, u in pairwise(sorted(levels)):
        yield t, t, True, True
        yield t, u, False, False
    yield H, H, True, True


def mid(s):
    return (s[0]+s[1])/2


@lru_cache(maxsize=512)
def absolute_cells(target):
    """Independent true-lag contacts, including zero and both sides of the wrap."""
    levels = raw.target_cuts(target)
    return tuple((box, raw.truth(target, *map(mid, box))) for box in product(axis(levels), repeat=2))


def starts(steps, target):
    """First appearance of every distinct absolute answer, even an impossible target."""
    first = {}
    for box, answer in absolute_cells(target):
        start = onset(steps, box)
        if start != NEVER:
            first[answer] = min(start, first.get(answer, NEVER))
    return first


def possible(first, k):
    return {answer for answer, start in first.items() if admitted(start, k)}


def union(answers):
    bits = None
    for answer in answers:
        if answer is not None:
            bits = (bits or 0) | answer
    return bits


def includes(zone, m, p):
    x, y, k, mp, pm = zone
    return (raw.inside(x, m) and raw.inside(y, p)
            and (not mp or m-p < k) and (not pm or p-m < k))


def probes(steps, k, target=None, other=()):
    """Vertical decomposition of raw constraints and reported zones at fixed κ."""
    constants = {ZERO, H}
    for s in steps:
        constants.update(raw.cuts_of(s))
    levels = {t+j for t in constants for j in (-k, ZERO, k) if 0 <= t+j <= H}
    if target is not None:
        levels.update(raw.target_cuts(target))
    levels.update(other)
    cuts = {x+j for x in levels for j in (-k, ZERO, k) if 0 <= x+j <= H}
    # Two passes also test the actual endpoints of each projection.
    points = set()
    for s in axis(cuts):
        m = mid(s)
        positions = levels | {v for v in (m-k, m+k) if 0 <= v <= H}
        for t in axis(positions):
            p = mid(t)
            points.add((m, p))
            points.add((p, m))
    return cuts, sorted(points)
