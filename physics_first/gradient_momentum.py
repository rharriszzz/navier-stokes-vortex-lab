"""R315. Rational feasibility of R314 with grid error h² grad(Phi) + O(h⁴)."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
import json
from math import factorial
from pathlib import Path

from . import compact_momentum as compact

# Jet labels are (component, x derivatives, y derivatives). Each product
# has two derivatives in total. The coefficients of Phi follow PLAN.md.
U, V = (0, 0, 0), (1, 0, 0)
UX, UY, VX, VY = (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1)
SCALARS = {
    'det': [(1, UX, VY), (-1, UY, VX)],
    'vorticity_squared': [(1, VX, VX), (1, UY, UY), (-2, VX, UY)],
    'ux_squared': [(1, UX, UX)],
    'normal': [(1, U, (0, 2, 0)), (1, V, (1, 0, 2))],
    'transverse': [(1, U, (0, 0, 2)), (1, V, (1, 2, 0))],
}


def jet(stream, label, extra_x: int) -> int:
    """Derivative at zero of (-psi_y, psi_x) for one stream monomial."""
    i, a, b = label
    if stream != (a+extra_x+i, b+1-i):
        return 0
    return (2*i-1)*factorial(stream[0])*factorial(stream[1])


def gradient(p, q) -> tuple[int, ...]:
    """Polarized x derivative of each scalar by the product rule."""
    return tuple(sum(f*jet(s, left, dx)*jet(t, right, 1-dx)
                     for f, left, right in terms
                     for s, t in ((p, q), (q, p)) for dx in (0, 1))
                 for terms in SCALARS.values())


def six_responses() -> list:
    """Use the R314 identity before testing the remaining equations."""
    path = Path(__file__).resolve().parents[1]/'docs/physics-first/r314/controls.json'
    cases = json.loads(path.read_text())['cases']
    terms = [gradient(*map(tuple, row['stream'])) for row in cases]
    total = [sum(F(row['weight'])*value for row, value in zip(cases, column))
             for column in zip(*terms)]
    target = sum(F(row['weight'])*F(row['required']) for row in cases)
    if (terms != [(0, 0, 0, 0, 0), (0, 0, 0, 0, 6), (0, 0, 0, 0, 0),
                  (0, 0, 0, 0, 24), (0, 8, 0, 0, 0), (12, 24, 0, 0, 0)]
            or total != [-6, -24, 0, 0, 0] or target != 1):
        raise ValueError('R314 necessary condition changed')
    return terms


def system():
    """Append -grad(Phi) to the left side, retaining all original targets."""
    columns, rows = compact.system()
    if len(columns) != 210 or len(rows) != 1272 or len(SCALARS) != 5:
        raise ValueError('unexpected R315 bounds')
    for k, row in enumerate(rows):
        if row.kind == 'degree_3':
            extra = {j: F(-v) for j, v in enumerate(gradient(*row.label), len(columns)) if v}
            rows[k] = row._replace(coefficients=row.coefficients | extra)
    return columns, rows


def solve() -> dict:
    six = six_responses()
    columns, rows = system()
    counts, solution, left = compact.eliminate(rows)
    compact.verify(rows, solution, left)
    report = dict(q_columns=len(columns), scalar_basis=list(SCALARS), six=six,
                  equations=len(rows), elimination=counts)
    if left:
        weights = defaultdict(list)
        for k in sorted(left):
            row = rows[k]
            weights[row.kind].append([str(left[k]), row.label])
        return dict(report, weights=weights)

    # Publish explicit signed products. No orbit numbering is needed for replay.
    coefficients = [[a, b, str(solution[j]*sign)] for j, col in enumerate(columns)
                    if j in solution for (a, b), sign in sorted(col.items())]
    phi = [str(solution.get(j, 0)) for j in range(len(columns), len(columns)+len(SCALARS))]
    return dict(report, phi=phi, products=coefficients)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = solve()
    with args.output.open('x') as out:
        print(json.dumps(data, indent=2), file=out)
    print('Witness' if 'phi' in data else 'Contradiction', 'pending independent checks')
