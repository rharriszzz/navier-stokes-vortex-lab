"""Check final signed movement displays at a chosen image increment. Standard library only."""
import argparse
from functools import cache
from itertools import product
from pathlib import Path

from .ring_components import Grid
from .ring_display import (DIGITS, axes, display, format_code, multiply, phase_range, projections,
                           unit)
from .ring_rounding_query import amount, arc, select, show


def reports(orders, grid, d, digits):
    """Read the marked movements directly, without consulting the matching windows."""
    @cache
    def save(i, j):
        return tuple(display(multiply(v, d), digits) for v in projections(grid.movement(i, j)))

    for site, width, number, i, j, k, l in orders:
        yield (site, width, number, i, j, k, l), save(i, j), save(k, l)


def query(d, x=None, z=None, digits=1, problem='pairs', measurement='combined',
          site=None, order=None, limit=3):
    if limit < 0:
        raise ValueError('expected a nonnegative example limit')
    q = unit(digits)
    grids = [Grid(*g) for g in product(axes(d, x), axes(d, z))]
    orders = select(Path(__file__).resolve().parents[1]/'docs/physics-first/r405',
                    problem, measurement, site)
    lines = [f'{problem} · {measurement} · image increment {show(d)} µm · display step {show(q)} µm']
    if not orders:
        return lines + ['No signed circulation link on this map.']
    if order is not None:
        orders = [item for item in orders if int(item[2]) == order]
        if len(orders) != 1:
            raise ValueError('order outside the selected map, reference or measurement')
    out, matched = [], set()

    def label(codes):
        return '('+', '.join(format_code(n, digits) for n in codes)+')'

    for grid in grids:
        kept = []
        for item, a, b in reports(orders, grid, d, digits):
            if a == b:
                matched.add(item[2])
            if a == b or order is not None:
                kept.append((item, a, b))
        if not kept:
            continue
        x_arc, z_arc = (arc(*phase_range(t, d), d) for t in (grid.x, grid.z))
        out.append(f'x {x_arc}    z {z_arc} µm    matching orders {sum(a == b for _, a, b in kept)}')
        for item, a, b in kept[:limit]:
            name, width, n, i, j, k, l = item
            out.append(f'  {name.title()} {width} mm    {i} → {j} {label(a)}    {k} → {l} {label(b)}'
                       f' µm    order {n}')
        if len(kept) > limit:
            out.append(f'  {len(kept)-limit} more omitted')
    lines.append(f'Distinct matching orders {len(matched)} of {len(orders)}')
    if out and (x is not None or z is not None):
        lines.append('Showing full phase ranges containing the chosen offsets.')
    return lines+out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('increment', 'x', 'z'):
        parser.add_argument('--'+name, nargs='+', required=name == 'increment', metavar='LENGTH',
                            help='µm, decimal or fraction or three integers a b c for (a + b√3)/c')
    parser.add_argument('--digits', type=int, choices=DIGITS, default=1)
    parser.add_argument('--problem', choices=('pairs', 'original'), default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int, help='show this order including its nonmatching readings')
    parser.add_argument('--limit', type=int, default=3, help='examples per phase rectangle')
    args = parser.parse_args()
    try:
        vals = [amount(item) if item else None for item in (args.increment, args.x, args.z)]
        lines = query(*vals, args.digits, args.problem, args.measurement, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
