"""R314. Exact constraints for a quadratic addition rho*Q/h to face momentum rates.

Use half-grid offsets relative to the output. For Q_x, even coordinates
denote u and odd coordinates denote v. The other output follows by exchange.
No equations of motion are advanced.
"""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
import json
from pathlib import Path
from typing import NamedTuple

Offset = tuple[int, int]
Pair = tuple[Offset, Offset]
Orbit = dict[Pair, int]
OFFSETS = tuple((x, y) for x, y in product(range(-4, 5), repeat=2) if x % 2 == y % 2)


def locality(pair: Pair) -> tuple:
    """Span of the triangle including the output, then squared lengths and label."""
    a, b = pair
    lengths = (*a, *b, a[0]-b[0], a[1]-b[1])
    return max(map(abs, lengths)), sum(x*x for x in lengths), pair


def basis() -> list[Orbit]:
    """One signed column per nonvanishing reflection orbit of unordered pairs."""
    columns = []
    for pair in combinations_with_replacement(OFFSETS, 2):
        orbit = {}
        for signs in product((1, -1), repeat=2):
            reflected = tuple(sorted((sx*signs[0], sy*signs[1]) for sx, sy in pair))
            # Transform the output x and each input component as polar vectors.
            sign = signs[0] * signs[pair[0][0] % 2] * signs[pair[1][0] % 2]
            if orbit.setdefault(reflected, sign) != sign:
                break  # A stabilizer reverses the sign.
        else:
            if pair == min(orbit):
                columns.append(orbit)
    return sorted(columns, key=lambda orbit: locality(min(orbit)))


class Equation(NamedTuple):
    kind: str
    label: tuple
    coefficients: dict[int, F]
    target: F


def relative_key(*sites) -> tuple:
    """Identify equal monomials up to a common translation, keeping multiplicity."""
    ordered = sorted(sites)
    _, x0, y0 = ordered[0]
    return tuple((i, x-x0, y-y0) for i, x, y in ordered)


def balances(columns: list[Orbit]):
    """Collect sum W.Q and both forces, then torque about the first input."""
    rows = {name: defaultdict(dict) for name in ('work', 'force', 'torque')}

    def add(kind, label, k, value):
        row = rows[kind][label]
        row[k] = row.get(k, 0) + value

    for k, orbit in enumerate(columns):
        for pair, sign in orbit.items():
            for i in (0, 1):
                sites = [(x % 2, x, y) if i == 0 else (1-x % 2, y, x) for x, y in pair]
                key = relative_key(*sites)
                add('work', relative_key((i, 0, 0), *sites), k, sign)
                add('force', (i, key), k, sign)
                _, x, y = min(sites)
                add('torque', key, k, sign*(y if i == 0 else -x))

    for kind, group in rows.items():
        for label, row in sorted(group.items()):
            nonzero = {k: F(v) for k, v in row.items() if v}
            if nonzero:
                yield Equation(kind, label, nonzero, F(0))


def samples(p: tuple[int, int]) -> dict[Offset, F]:
    """Face means for stream x^a y^b at h=1, from endpoint differences."""
    a, b = p
    means = {}
    for x, y in OFFSETS:
        numerator = (x**a*((y-1)**b-(y+1)**b) if x % 2 == 0
                     else ((x+1)**a-(x-1)**a)*y**b)
        means[x, y] = F(numerator, 2**(a+b))
    return means


def reference(w: dict[Offset, F]) -> F:
    """R301 x acceleration at h=1 after subtracting the face mass tendency."""
    u = w[0, 0]
    north = w[-1, 1]+w[1, 1]
    south = w[-1, -1]+w[1, -1]
    return (w[-2, 0]**2-w[2, 0]**2 - north*(w[0, 2]-u) - south*(u-w[0, -2]))/4


def advect(p, q) -> F:
    """Transverse mean of -(U[p].grad)u[q] on the x face at zero for h=1."""
    a, b = p
    c, d = q
    power = b+d-2
    if a+c != 1 or power < 0 or power % 2:
        return F(0)
    return F(d*(a*(d-1)-b*c), (power+1)*2**power)


def moments(columns: list[Orbit]):
    """Polarize the degree-one and degree-three coefficients of h*acceleration."""
    fields = {(a, n-a): samples((a, n-a)) for n in range(1, 5) for a in range(n+1)}
    for p, q in combinations_with_replacement(fields, 2):
        degree = sum(p)+sum(q)-2
        if degree not in (1, 3):
            continue
        u, v = fields[p], fields[q]
        together = {r: u[r]+v[r] for r in OFFSETS}
        target = advect(p, q)+advect(q, p) - reference(together)+reference(u)+reference(v)
        products = {(a, b): u[a]*v[b]+v[a]*u[b] for col in columns for a, b in col}
        row = {}
        for k, col in enumerate(columns):
            value = sum(s*products[r] for r, s in col.items())
            if value:
                row[k] = value
        yield Equation('degree_'+str(degree), (p, q), row, target)


def subtract(row: dict, factor: F, source: dict) -> None:
    """Sparse exact row operation, dropping zeros."""
    for k, x in source.items():
        value = row.get(k, 0)-factor*x
        if value:
            row[k] = value
        else:
            row.pop(k, None)


def eliminate(equations: list[Equation]) -> tuple[dict, dict, dict]:
    """Return pivot counts, witness entries and a left certificate if inconsistent."""
    pivots, counts = {}, {}
    for number, eq in enumerate(equations):
        report = counts.setdefault(eq.kind, dict(rows=0, pivots=0))
        report['rows'] += 1
        row, rhs, combination = eq.coefficients.copy(), eq.target, {number: F(1)}
        while row:
            j = min(row)
            multiplier = row[j]
            if j not in pivots:
                pivots[j] = ({k: v/multiplier for k, v in row.items()},
                             rhs/multiplier, {k: v/multiplier for k, v in combination.items()})
                report['pivots'] += 1
                break
            pivot, target, provenance = pivots[j]
            subtract(row, multiplier, pivot)
            subtract(combination, multiplier, provenance)
            rhs -= multiplier*target
        else:
            if rhs:
                return counts, {}, {k: v/rhs for k, v in combination.items()}

    solution = {}
    for j in sorted(pivots, reverse=True):
        row, rhs, _ = pivots[j]
        value = rhs-sum(a*solution.get(k, 0) for k, a in row.items() if k != j)
        if value:
            solution[j] = value
    return counts, solution, {}


def verify(equations: list[Equation], solution: dict, contradiction: dict) -> None:
    """Substitute directly in the original system or check a normalized 0 = 1."""
    if contradiction:
        total, rhs = {}, F(0)
        for k, value in contradiction.items():
            eq = equations[k]
            subtract(total, -value, eq.coefficients)
            rhs += value*eq.target
        if total or rhs != 1:
            raise ValueError('invalid contradiction')
    else:
        for eq in equations:
            if sum(v*solution.get(k, 0) for k, v in eq.coefficients.items()) != eq.target:
                raise ValueError(f'invalid witness at {eq.kind}, {eq.label}')


def system() -> tuple[list[Orbit], list[Equation]]:
    columns = basis()
    rows = list(balances(columns))
    accuracy = list(moments(columns))
    if not (len(OFFSETS) == 41 and len(columns) <= 861 and len(rows) <= 3*1722
            and len(accuracy) == 28):
        raise ValueError('unexpected stencil or equation bounds')
    return columns, rows+accuracy


def certificate() -> dict:
    """Keep explicit monomials so the contradiction can be checked without this module."""
    columns, rows = system()
    counts, solution, left = eliminate(rows)
    verify(rows, solution, left)
    if not left:
        raise ValueError('expected the R314 incompatibility')
    terms = defaultdict(list)
    for k in sorted(left):
        eq = rows[k]
        terms[eq.kind].append([str(left[k]), eq.label])
    return dict(samples=len(OFFSETS), products=len(OFFSETS)*(len(OFFSETS)+1)//2,
                retained=sum(map(len, columns)), columns=len(columns), equations=len(rows),
                through_first_contradiction=counts, weights=terms)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = certificate()
    with args.output.open('x') as out:
        print(json.dumps(data, indent=2), file=out)
    print('Exact contradiction. Check the saved weights independently.')
