"""R398. Exact joint feasibility of two homogeneous equations in one box."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import gcd

from .ring_consistent import budget, dot, sign
from .ring_radius import require


def primitive(row):
    """First nonzero coefficient positive. Zero denotes a redundant equality."""
    scale = gcd(*row)
    if not scale:
        return tuple(row)
    scale *= sign(next(v for v in row if v))
    return tuple(v//scale for v in row)


def inside(values, centers, costs):
    return all(q >= 0 and abs(x-h) <= 4*q for x, h, q in zip(values, centers, costs, strict=True))


def endpoint(a, b, centers, costs, sense):
    """Minimize sense times b·x at a·x = 0. Fill the cheapest increments first."""
    require(sense in (-1, 1), 'invalid sense')
    x = []
    order = []
    for i, (u, v, h, q) in enumerate(zip(a, b, centers, costs, strict=True)):
        require(q >= 0, 'negative radius')
        if u:
            x.append(h-4*sign(u)*q)
            order.append((F(sense*v, u), i))
        else:
            x.append(h-4*sense*sign(v)*q)
    need = -dot(a, x)
    require(need >= 0, 'first equality below range')
    for _, i in sorted(order):
        amount = min(need, 8*costs[i]*abs(a[i]))
        x[i] += F(amount, a[i])
        need -= amount
    require(not need and not dot(a, x) and inside(x, centers, costs), 'first equality infeasible')
    return tuple(x)


def separation(a, b, centers, costs):
    """Test supporting lines of the planar image. Include both axes for degeneracies."""
    axes = {(1, 0), (0, 1)}
    axes.update(primitive((v, -u)) for u, v in zip(a, b, strict=True) if u or v)
    candidates = []
    for p, t in sorted(axes):
        d = tuple(p*u+t*v for u, v in zip(a, b, strict=True))
        center = dot(d, centers)
        gap = abs(center)-4*budget(d, costs)
        if gap > 0:
            candidates.append((gap, sign(center)*p, sign(center)*t))
    return max(candidates, default=None)


@dataclass(frozen=True)
class Range:
    low: F
    high: F
    solution: tuple | None
    exclusion: tuple | None


def together(a, b, centers, costs):
    left = endpoint(a, b, centers, costs, 1)
    right = endpoint(a, b, centers, costs, -1)
    lo, hi = dot(b, left), dot(b, right)
    require(lo <= hi, 'endpoint order')
    cut = separation(a, b, centers, costs)
    require((cut is None) == (lo <= 0 <= hi), 'support test disagrees')
    if cut is not None:
        return Range(lo, hi, None, cut)
    t = -lo/(hi-lo) if hi != lo else F(0)
    x = tuple((1-t)*v+t*w for v, w in zip(left, right, strict=True))
    require(inside(x, centers, costs) and not dot(a, x) and not dot(b, x), 'no joint witness')
    return Range(lo, hi, x, None)


def maximal(graph):
    """All maximal sets of mutually compatible equations, with deterministic pivoting."""
    def expand(chosen, available, done):
        if not available and not done:
            yield frozenset(chosen)
            return
        pivot = min(available | done, key=lambda i: (-len(available & graph[i]), i))
        for i in sorted(available-graph[pivot]):
            yield from expand(chosen | {i}, available & graph[i], done & graph[i])
            available.remove(i)
            done.add(i)
    yield from expand(set(), set(graph), set())
