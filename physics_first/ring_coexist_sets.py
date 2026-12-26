"""Certify complete families by construction or by excluding explicit triples.

A construction may set the ten residuals to their centers. An exclusion
uses all 16 costs. No unresolved family is ever marked feasible.
"""
from fractions import Fraction as F
from itertools import combinations, product

from .ring_coexist import inside, maximal, primitive
from .ring_consistent import budget, dot, sign
from .ring_radius import require


def reduce_rows(rows, order):
    """Eliminate using the supplied column order. Return pivot columns and reduced rows."""
    a = [list(map(F, row)) for row in rows if any(row)]
    pivots = []
    for j in order:
        i = len(pivots)
        r = next((r for r in range(i, len(a)) if a[r][j]), None)
        if r is None:
            continue
        a[r], a[i] = a[i], a[r]
        a[i] = [x/a[i][j] for x in a[i]]
        for r in range(len(a)):
            if r != i and a[r][j]:
                a[r] = [x-a[r][j]*y for x, y in zip(a[r], a[i], strict=True)]
        pivots.append(j)
    return tuple(pivots), a[:len(pivots)]


def construct(rows, centers, costs):
    """Solve on the first six coordinates with residuals fixed at zero."""
    require(not any(centers[6:]), 'nonzero residual center')
    cols = tuple(range(6))
    basis, reduced = reduce_rows([a[:6] for a in rows], cols)
    for pivots in combinations(cols, len(basis)):
        free = tuple(i for i in cols if i not in pivots)
        p, r = reduce_rows(reduced, pivots)
        if p != pivots:
            continue
        for signs in product((0, -1, 1), repeat=len(free)):
            x = list(centers)
            for j, s in zip(free, signs, strict=True):
                x[j] += 4*s*costs[j]
            for i, row in zip(p, r, strict=True):
                x[i] = -sum((row[j]*x[j] for j in free), F(0))
            if inside(x, centers, costs):
                require(all(not dot(a, x) for a in rows), 'construction fails substitution')
                return tuple(x)
    return None


def triple_cut(forms, ids, centers, costs):
    """Try a combination that eliminates two columns and cannot attain zero."""
    for triple in combinations(sorted(ids), 3):
        rows = [forms[i] for i in triple]
        columns = tuple(zip(*rows, strict=True))
        tried = set()
        for (a, b, c), (x, y, z) in combinations(columns, 2):
            weights = primitive((b*z-c*y, c*x-a*z, a*y-b*x))
            if not all(weights) or weights in tried:
                continue
            tried.add(weights)
            d = tuple(sum(w*t for w, t in zip(weights, col, strict=True)) for col in columns)
            h = dot(d, centers)
            gap = abs(h)-4*budget(d, costs)
            if gap > 0:
                return triple, tuple(sign(h)*w for w in weights), gap
    return None


def families(forms, graph, centers, costs):
    """Cover every feasible subset with validated simultaneous assignments."""
    cuts, solved = {}, {}
    visited = set()

    def visit(ids):
        if ids in visited or any(ids <= s for s in solved):
            return
        visited.add(ids)
        x = construct([forms[i] for i in sorted(ids)], centers, costs)
        if x is not None:
            complete = frozenset(i for i, a in forms.items() if not dot(a, x))
            require(ids <= complete and all(complete-{i} <= graph[i] for i in complete),
                    'family conflicts with pair test')
            solved.setdefault(complete, x)
            return
        result = triple_cut(forms, ids, centers, costs)
        require(result is not None, 'no certificate for family')
        triple, weights, gap = result
        cuts[triple] = weights, gap
        for i in triple:
            visit(ids-{i})

    candidates = list(maximal(graph))
    for ids in candidates:
        visit(ids)
    final = {v: x for v, x in solved.items() if not any(v < w for w in solved)}
    return candidates, cuts, final
