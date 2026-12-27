"""Look up ambiguous redraws after retaining selected image directions."""
import argparse
import csv
from itertools import product
from pathlib import Path

from .ring_arrows import NAMES, READOUTS, arrows, label, selection
from .ring_clearance import Comparison
from .ring_components import Grid
from .ring_display import axes
from .ring_display_query import reports
from .ring_rounding_query import amount, select

DOCS = Path(__file__).resolve().parents[1]/'docs/physics-first'


def windows():
    with (DOCS/'r409/orders.csv').open(newline='') as stream:
        return {r['number']: r['windows'] for r in csv.DictReader(stream) if r['matched'] == '1'}


def possible(orders, mask, readout, increment=None, x=None, z=None):
    """One entry per qualifying order, including its surviving tenths windows."""
    keep = [r for r in orders if arrows(Comparison(*r[-4:])).agrees(mask)]
    if readout == 'directions':
        if any(v is not None for v in (increment, x, z)):
            raise ValueError('directions are constant throughout the image range')
        return [(item, '') for item in keep]
    if readout not in READOUTS:
        raise ValueError('unknown readout')
    if increment is None:
        if x is not None or z is not None:
            raise ValueError('specify the image increment for a fixed phase')
        if readout == 'hundredths':
            return []
        hits = windows()
        return [(item, hits[item[2]]) for item in keep if item[2] in hits]
    digits = 1 if readout == 'tenths' else 2
    found = set()
    for g in product(axes(increment, x), axes(increment, z)):
        for item, a, b in reports(keep, Grid(*g), increment, digits):
            if a == b:
                found.add(item[2])
    return [(item, '') for item in keep if item[2] in found]


def arrows_text(components):
    names = {1: ('right', 'up'), 0: ('still', 'still'), -1: ('left', 'down')}
    x, z, u, v = components
    return f'({names[x][0]}, {names[z][1]})  ({names[u][0]}, {names[v][1]})'


def query(keep=NAMES, readout='directions', problem='pairs', measurement='combined',
          site=None, limit=3, increment=None, x=None, z=None):
    if limit < 0:
        raise ValueError('expected nonnegative example limit')
    mask = selection(keep)
    orders = select(DOCS/'r405', problem, measurement, site)
    lines = [f'{problem} · {measurement} · {readout} · keep {label(mask)}']
    found = possible(orders, mask, readout, increment, x, z)
    if not orders:
        return lines + ['No signed circulation link on this map.']
    # Pair reversal preserves the two endpoint IDs as an unordered pair.
    count = len({(site, width, i, j, min(k, l), max(k, l))
                 for (site, width, n, i, j, k, l), w in found})
    lines.append(f'Matching orders {len(found)} of {len(orders)}    Distinct comparisons {count}')
    if found and limit:
        lines.append('Full directions, facing then far. Only selected signs must agree.')
    for (name, width, n, i, j, k, l), wins in found[:limit]:
        detail = f'    R409 windows {wins}' if wins else ''
        lines.append(f'{name.title()} {width} mm    order {n}'+detail)
        a = arrows(Comparison(i, j, k, l))
        lines.append(f'  {i} → {j}    {arrows_text(a.a)}')
        lines.append(f'  {k} → {l}    {arrows_text(a.b)}')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keep', nargs='*', choices=NAMES, default=NAMES,
                        help='facing fx, fz and far bx, bz. Empty selects none. Default all four.')
    parser.add_argument('--readout', choices=READOUTS, default='directions')
    parser.add_argument('--problem', choices=('pairs', 'original'), default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--limit', type=int, default=3)
    for name in ('increment', 'x', 'z'):
        parser.add_argument('--'+name, nargs='+', metavar='LENGTH',
                            help='in µm, decimal, fraction or x z den for (x + z√3)/den')
    args = parser.parse_args()
    try:
        vals = [amount(item) if item else None for item in (args.increment, args.x, args.z)]
        lines = query(args.keep, args.readout, args.problem, args.measurement,
                      args.map, args.limit, *vals)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
