"""Closest approaches at a specified image increment in µm. Standard library only."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_clearance import Comparison, ONE, best, rates, scaled
from .ring_components import Grid, choices, projected
from .ring_components_query import arc
from .ring_rounding import Length
from .ring_rounding_query import select, show


def minima(orders, grids):
    """Return the exact closest rates over all selected orders and phases."""
    if not orders:
        return []
    pairs = [Comparison(*item[-4:]) for item in orders]
    winners, minimum = [], None
    for grid in grids:
        value, tied = best((v, i) for i, v in enumerate(rates(pairs, grid)))
        if minimum is None or value < minimum:
            minimum, winners = value, []
        if value == minimum:
            winners.append((grid, value, tied))
    return winners


def query(delta, x=None, z=None, problem='pairs', measurement='combined', site=None,
          limit=3, half_width=None):
    if not 0 < delta <= ONE:
        raise ValueError('expected 0 < increment ≤ 1 µm')
    if limit < 0 or (half_width is not None and half_width < 0):
        raise ValueError('limit and interval half-width must be nonnegative')
    grids = [Grid(*g) for g in product(choices(delta, x), choices(delta, z))]
    orders = select(Path(__file__).resolve().parents[1]/'docs/physics-first/r405',
                    problem, measurement, site)
    lines = [f'{problem} · {measurement} · image increment {delta} µm']
    if not orders:
        return lines + ['No signed circulation link on this map.']
    found = minima(orders, grids)
    gap = scaled(found[0][1], delta)
    lines.append(f'Closest gap {show(gap)} µm  ≈ {gap.decimal} µm')
    if half_width is not None:
        w = Length(half_width.numerator, 0, half_width.denominator)
        verdict = 'possible' if gap <= w*2 else 'excluded'
        lines.append(f'Overlap at ±{half_width} µm per movement is {verdict} for closed intervals.')
    count = len({k for g, v, tied in found for k in tied})
    lines.append(f'Closest orders {count}    Phase rectangles {len(found)}')
    if x is not None or z is not None:
        lines.append('Showing the full phase ranges containing the selected offsets.')
    for grid, value, tied in found:
        lines.append(f'x {arc(grid.x, delta)}    z {arc(grid.z, delta)} µm    orders {len(tied)}')
        for m in tied[:limit]:
            name, width, number, i, j, k, l = orders[m]
            a, b = (projected(grid.movement(*pair), delta) for pair in ((i, j), (k, l)))
            lines.append(f'  {name.title()} {width} mm    {i} → {j} ({show(a[0])}, {show(a[1])})'
                         f'    {k} → {l} ({show(b[0])}, {show(b[1])}) µm    order {number}')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='image increment in µm through 1')
    for k in ('x', 'z'):
        parser.add_argument('--'+k, type=F, help='fixed phase in µm, fraction or decimal')
    parser.add_argument('--problem', choices=('pairs', 'original'), default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--limit', type=int, default=3, help='examples per closest phase rectangle')
    parser.add_argument('--half-width', type=F, help='optional final movement interval radius in µm')
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.x, args.z, args.problem, args.measurement,
                      args.map, args.limit, args.half_width)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
