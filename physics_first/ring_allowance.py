"""R399. Minimum common cost multiplier for a set of circulation equalities."""
from dataclasses import dataclass
from fractions import Fraction as F
from math import gcd, lcm

from .ring_consistent import budget, dot
from .ring_radius import require


@dataclass(frozen=True)
class Limit:
    """A feasible point and an integer combination proving its optimality."""

    factor: F
    values: tuple[F, ...]
    weights: tuple[int, ...]


def _solve(inequalities, variables):
    """Minimize the first nonnegative variable with exact dual simplex.

    Each constraint is (coefficients, upper bound). Start with slack
    variables basic. The last row contains the reduced costs and the
    negative objective value. Use least variable index to break ties.
    """
    m = len(inequalities)
    n = variables + m
    basis = list(range(variables, n))
    tableau = []
    for i, (row, rhs) in enumerate(inequalities):
        require(len(row) == variables, 'inequality length')
        slack = [0]*m
        slack[i] = 1
        tableau.append([*map(F, row), *slack, F(rhs)])
    cost = [1] + [0]*n
    tableau.append(cost)
    while True:
        i = min((i for i in range(m) if tableau[i][-1] < 0), key=basis.__getitem__, default=None)
        if i is None:
            break
        row = tableau[i]
        choices = ((F(cost[j], -a), j) for j, a in enumerate(row[:-1]) if a < 0)
        pivot = min(choices, default=None)
        require(pivot is not None, 'no finite multiplier')
        _, j = pivot
        divisor = row[j]
        pivot_row = [(k, F(v, divisor)) for k, v in enumerate(row) if v]
        for k, v in pivot_row:
            row[k] = v
        for other in tableau:
            if other is not row and (multiple := other[j]):
                for k, v in pivot_row:
                    other[k] -= multiple*v
        basis[i] = j
        require(min(cost[:-1]) >= 0, 'negative reduced cost')
    result = [F(0)]*n
    for i, j in enumerate(basis):
        result[j] = tableau[i][-1]
    require(result[0] == -cost[-1], 'objective value')
    return result[:variables], cost[variables:-1]


def check(rows, centers, costs, limit):
    """Only exact bounds and substitutions are needed to verify the answer."""
    t, x, w = limit.factor, limit.values, limit.weights
    require(t >= 0 and len(w) == len(rows), 'invalid multiplier or weights')
    require(all(q >= 0 and abs(v-h) <= t*q for v, h, q in zip(x, centers, costs, strict=True)),
            'outside box')
    require(all(not dot(a, x) for a in rows), 'common assignment')
    if not t:
        require(not any(w), 'spurious lower bound')
        return
    d = tuple(dot(w, col) for col in zip(*rows, strict=True))
    support = budget(d, costs)
    require(support > 0 and dot(d, centers) == t*support, 'missing lower bound')


def minimum(rows, centers, costs) -> Limit:
    """Solve a·x = 0 for every row a with |x_j−h_j| ≤ t q_j, minimizing t.

    Let z = x−h+tq. The inequalities 0 ≤ z ≤ 2tq and the two signs
    of each equation use only nonnegative variables t, z. No residual
    or other positive cost is fixed during the minimization.
    """
    rows = tuple(tuple(a) for a in rows)
    h, q = tuple(map(F, centers)), tuple(map(F, costs))
    require(len(h) == len(q) and all(v >= 0 for v in q), 'invalid term costs')
    require(all(len(a) == len(h) for a in rows), 'equation length')
    if all(not dot(a, h) for a in rows):
        return Limit(F(0), h, (0,)*len(rows))

    # Coordinates absent from every equation can stay at their centers.
    free = [j for j, v in enumerate(q) if v and any(a[j] for a in rows)]
    constraints = []
    for a in rows:
        coefficients = [-dot(a, q), *(a[j] for j in free)]
        rhs = -dot(a, h)
        constraints.extend([(coefficients, rhs), ([-v for v in coefficients], -rhs)])
    for k, j in enumerate(free):
        bound = [-2*q[j]] + [0]*len(free)
        bound[k+1] = 1
        constraints.append((bound, 0))

    (t, *z), dual = _solve(constraints, 1+len(free))
    values = list(h)
    for j, v in zip(free, z, strict=True):
        values[j] += v-t*q[j]
    weights = [dual[2*i]-dual[2*i+1] for i in range(len(rows))]
    scale = lcm(*(w.denominator for w in weights))
    integers = [int(w*scale) for w in weights]
    common = gcd(*integers)
    require(common > 0, 'empty dual support')
    result = Limit(t, tuple(values), tuple(v//common for v in integers))
    check(rows, h, q, result)
    return result


def single(row, centers, costs) -> F:
    """First contact for one equality, including an identity."""
    require(all(v >= 0 for v in costs), 'negative cost')
    a, b = abs(dot(row, centers)), budget(row, costs)
    require(b or not a, 'fixed nonzero difference')
    return a/b if b else F(0)


def largest(groups):
    """Drop subsets, retaining the empty set when it is the only possibility."""
    kept = []
    for group in sorted(set(groups), key=lambda g: (-len(g), sorted(g))):
        if not any(group <= other for other in kept):
            kept.append(group)
    return kept


@dataclass(frozen=True)
class Family:
    """An assignment and a bound for every subset containing its weighted rows."""

    equations: frozenset[int]
    limit: Limit

    @property
    def support(self):
        return frozenset(i for i, w in zip(sorted(self.equations), self.limit.weights, strict=True) if w)


def sweep(forms, full, centers, costs) -> tuple[Family, ...]:
    """Cover all smaller ranges starting from the verified fourfold families.

    The last family to become possible at a given step has multiplier t.
    Below t it must lose at least one weighted equation. Branch over those
    omissions, removing any equations already excluded on their own. The
    maximum factor can repeat, but every split strictly decreases the set.
    """
    thresholds = {i: single(a, centers, costs) for i, a in forms.items()}
    groups = largest(full)
    require(groups and set().union(*groups) == set(forms), 'incomplete starting cover')
    solved = {}
    ceiling = F(4)
    while True:
        for g in groups:
            if g not in solved:
                proof = minimum([forms[i] for i in sorted(g)], centers, costs)
                solved[g] = Family(g, proof)
        t = max(solved[g].limit.factor for g in groups)
        require(t <= ceiling, 'larger multiplier after restriction to fewer equations')
        if not t:
            break
        ceiling = t
        blocked = {i for i, first in thresholds.items() if first >= t}
        smaller = []
        for g in groups:
            if g & blocked:
                smaller.append(g-blocked)
            elif solved[g].limit.factor < t:
                smaller.append(g)
            else:
                smaller.extend(g-{i} for i in sorted(solved[g].support))
        groups = largest(smaller)
    return tuple(solved.values())


def active(proofs, t):
    """One representative of each maximal equation set available by t."""
    choices = {p.equations: i for i, p in enumerate(proofs, 1) if p.limit.factor <= t}
    return [choices[g] for g in largest(choices)]
