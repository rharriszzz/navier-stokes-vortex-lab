"""Look up possible R407 phase pairs and signed movements. Standard library only."""
import argparse
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_components import Axis, Grid, choices, projected
from .ring_rounding_query import select, show


def arc(axis: Axis, d: F) -> str:
    """Return the half-open arc as a subset of [0, d)."""
    lo, hi = axis.arc(d)
    if hi-lo == d:
        return f'[0, {d})'
    if lo >= 0:
        return f'({lo}, {hi}]'
    if hi < 0:
        return f'({d+lo}, {d+hi}]'
    head = '{0}' if not hi else f'[0, {hi}]'
    return f'{head} ∪ ({d+lo}, {d})'


def matches(orders, grid: Grid):
    for name, width, number, i, j, k, l in orders:
        a = grid.movement(i, j)
        if a == grid.movement(k, l):
            yield name, width, number, i, j, k, l, a


def query(delta: F, x=None, z=None, problem='pairs', measurement='combined', site=None, limit=3):
    """Fix either or both phases, or show every phase interval."""
    if limit < 0:
        raise ValueError('expected a nonnegative output limit')
    axes = choices(delta, x), choices(delta, z)
    orders = select(Path(__file__).resolve().parents[1]/'docs/physics-first/r405',
                    problem, measurement, site)
    lines = [f'{problem} · {measurement} · increment {delta} µm']
    if not orders:
        return lines + ['No signed circulation link on this map.']
    for ax, az in product(*axes):
        grid = Grid(ax, az)
        found = list(matches(orders, grid))
        lines.append(f'x {arc(ax, delta)}    z {arc(az, delta)} µm    matching orders {len(found)}')
        for name, width, number, i, j, k, l, steps in found[:limit]:
            f, b = projected(steps, delta)
            lines.append(f'  {name.title()} {width} mm    {i} → {j} against {k} → {l}'
                         f'    ({show(f)}, {show(b)}) µm    order {number}')
        if len(found) > limit:
            lines.append(f'  {len(found)-limit} further orders omitted')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='µm, positive decimal or fraction')
    for name in ('x', 'z'):
        parser.add_argument('--'+name, type=F, help='fixed phase in µm, decimal or fraction')
    parser.add_argument('--problem', choices=('pairs', 'original'), default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--limit', type=int, default=3, help='examples to print per pair of intervals')
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.x, args.z, args.problem, args.measurement, args.map, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
