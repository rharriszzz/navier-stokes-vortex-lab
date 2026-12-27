"""Read joint bounds on the center shift and the relative phase. Standard library only."""
import argparse
from fractions import Fraction as F
from itertools import product

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_coupling import HORIZONTAL, KEPT, check, directions, limits, pieces, possible, read
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_vertical_query import distinct


def describe(row, d, item, kept, gaps):
    site, width, n, i, j, k, l = row
    x, a, b = item
    lines = [f'{site.title()} {width} mm    order {n}    x cells {x}']
    for h, t, (u, v) in zip(x, (a, b), ((i, j), (k, l)), strict=True):
        r = read(u, v, d, h, t)
        steps, start, ref = r.saved(kept, gaps)
        lines.append(f'  {u} → {v}    x {r.x}    facing {t.facing}    far {t.far}    '
                     f's {t.shift}    λ {t.lag}')
        lines.append(f'  steps {steps}    retained {start}    gaps {ref}')
    return lines


def query(d, radius=None, lag=None, kept='difference', gaps=False, problem='pairs',
          measurement='position', horizontal='hidden', site=None, order=None, limit=1):
    check(d, 0 if radius is None else radius, 0 if lag is None else lag, kept, gaps, horizontal)
    if type(limit) is not int or limit < 0:
        raise ValueError('expected a nonnegative example limit')
    rows = select(DOCS/'r405', problem, measurement, site)
    if order is not None:
        rows = [r for r in rows if r[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · eligible orders {len(rows)}',
             f'start {kept} · gaps {"both sides" if gaps else "omitted"} · ρ and ν in µm']
    if not rows:
        return lines + ['No signed circulation link on this map.']

    def intervals(q, axis):
        return [(q, q, q)] if q is not None else pieces(d, gaps, axis)

    pool = [r for r in rows if directions(r[3:])]
    bounds = {p for row in pool if (p := limits(row[3:], d, kept, gaps, horizontal))}
    if not bounds:
        return lines + ['No conflict for any allowed bounds.']
    first = min(bounds)
    lines.append(f'First conflict requires ρ > {first.radius} and ν > {first.lag} µm.')
    for (a, b, r), (c, e, v) in product(intervals(radius, 'radius'), intervals(lag, 'lag')):
        found = []
        for row in pool:
            example = possible(row[3:], d, r, v, kept, gaps, horizontal)
            if example is not None:
                found.append((row, example))
        count = distinct(row for row, _ in found)
        lines.append(f'ρ {label(a, b)}    ν {label(c, e)}    orders {len(found)}    comparisons {count}')
        if radius is not None and lag is not None:
            for row, item in found[:limit]:
                lines.extend(describe(row, d, item, kept, gaps))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm')
    parser.add_argument('--radius', type=F, help='bound ρ on |s| in µm')
    parser.add_argument('--lag-bound', type=F, help='bound ν on |λ| in µm')
    parser.add_argument('--keep', choices=KEPT, default='difference')
    parser.add_argument('--gaps', action='store_true', help='retain both ordered gaps on each side')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.radius, args.lag_bound, args.keep, args.gaps, args.problem,
                      args.measurement, args.horizontal, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
