"""R435. Check whole (m,p,Δ) regions by exact three-plane intersections.

This test knows nothing about the order of the observations, the path
graph or the calculation's elimination order. For a bounded polyhedron
the closure with inequalities weakened has vertices, even for an
isolated segment or point. Test the original strict rows on its faces.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import gcd, lcm


def _integers(a, b, c, h, strict):
    scale = lcm(c.denominator, h.denominator)
    p, q, r, s = a*scale, b*scale, int(c*scale), int(h*scale)
    unit = gcd(p, q, r, s) or 1
    return p//unit, q//unit, r//unit, s//unit, strict


def _rows(component, maximum):
    """Clear denominators in a m + b p + c Δ ≤ h. Include the change domain."""
    result = {(0, 0, -1, 0, False), _integers(0, 0, 1, maximum, False)}
    for i, j, value, rate, strict in component:
        def coefficient(v):
            return int(i == v)+int(j == v)-int(i == -v)-int(j == -v)
        result.add(_integers(coefficient(1), coefficient(2), -rate, value, strict))
    return tuple(sorted(result))


def _cross(u, v):
    a, b, c = u[:3]
    d, e, f = v[:3]
    return b*f-c*e, c*d-a*f, a*e-b*d


def _point(x, y, z):
    """Cramer's rule. Keep one positive denominator for all three coordinates."""
    u = _cross(y, z)
    denom = x[0]*u[0]+x[1]*u[1]+x[2]*u[2]
    if not denom:
        return None
    v, w = _cross(z, x), _cross(x, y)
    a, b, c = (x[3]*u[i]+y[3]*v[i]+z[3]*w[i] for i in range(3))
    return (a, b, c, denom) if denom > 0 else (-a, -b, -c, -denom)


def _gap(row, point):
    a, b, c, h, _ = row
    m, p, d, q = point
    return a*m+b*p+c*d-h*q


def _actual(vertices):
    # Average all retained vertices. This lies strictly inside every
    # required open face iff no strict row is tight at every vertex.
    it = iter(vertices)
    common = next(it, None)
    if common is None:
        return False
    for active in it:
        common &= active
    return not common


@lru_cache(maxsize=1024)
def _vertices(rows):
    vertices = {}
    for triple in combinations(rows, 3):
        point = _point(*triple)
        if not point or point in vertices:
            continue
        tight = 0
        for j, row in enumerate(rows):
            gap = _gap(row, point)
            if gap > 0:
                break
            if not gap and row[-1]:
                tight |= 1 << j
        else:
            vertices[point] = tight
    return vertices if _actual(vertices.values()) else {}


def _can_violate(vertices, row):
    contact = []
    for pt, active in vertices.items():
        gap = _gap(row, pt)
        if gap > 0:
            # A short segment toward an actual point preserves the violation.
            return True
        if not gap and row[-1]:
            contact.append(active)
    return _actual(contact)


def _outside(rows, alternatives):
    vertices = _vertices(rows)
    if not vertices:
        return False
    if not alternatives:
        return True
    cuts = []
    for other in alternatives:
        remaining = tuple(q for q in other if _can_violate(vertices, q))
        if not remaining:
            return False
        cuts.append(remaining)
    if len(cuts) == 1:
        return True
    cuts.sort(key=len)
    # Use the first inequality violated in this component. Negation
    # flips inclusion. Each child must also avoid the remaining union.
    for a, b, c, h, s in cuts[0]:
        if _outside((*rows, (-a, -b, -c, -h, not s)), cuts[1:]):
            return True
        rows = (*rows, (a, b, c, h, s))
    return False


def equal(left, right, maximum: F) -> bool:
    """Exact set equality over the entire closed interval of Δ."""
    a, b = (tuple(dict.fromkeys(_rows(q, maximum) for q in parts))
            for parts in (left, right))
    return not (any(_outside(r, b) for r in a) or any(_outside(r, a) for r in b))
