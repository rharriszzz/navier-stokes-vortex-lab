"""Compare signed movement counts when the far levels meet the grid at another phase."""
import argparse
from fractions import Fraction as F

from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_lag import (HORIZONTAL, MODES, PATTERNS, REFERENCES, SELECTIONS, STARTS,
                       check_amount, directions, fields, parts, possible, record, reference)
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_vertical_query import distinct


def describe(row, d, item, kept, ref):
    site, width, n, i, j, k, l = row
    x, z, a, b = item
    lines = [f'{site.title()} {width} mm    order {n}    x cells {x}    z cells {z}']
    for h, v, p, start, end in zip(x, (z[:2], z[2:]), (a, b), (i, k), (j, l), strict=True):
        r = record(start, end, h, v)
        lines.append(f'  {start} → {end}    x {PATTERNS[h].sample(d)}    lag {p.lag}    '
                     f'facing {p.facing}    far {p.far}    start {r.start}')
        lines.append(f'  retained {fields(r.start, kept)}    equal {reference(v, ref)}    steps {r.steps}')
    return lines


def query(d, mode='fixed', amount=None, kept='none', ref='none', problem='pairs',
          measurement='position', horizontal='hidden', site=None, order=None, limit=1):
    check_amount(d, mode, F(0) if amount is None else amount)
    if (kept, ref) not in SELECTIONS or horizontal not in HORIZONTAL or limit < 0:
        raise ValueError('invalid observation or example limit')
    rows = select(DOCS/'r405', problem, measurement, site)
    if order is not None:
        rows = [r for r in rows if r[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    kind = 'signed lag' if mode == 'fixed' else 'lag bound'
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · eligible orders {len(rows)}',
             f'{mode} · {kind} in µm · start {kept} · gap equality {ref}']
    if not rows:
        return lines + ['No signed circulation link on this map.']
    pool = [r for r in rows if directions(r[3:])]
    ranges = [(amount, amount, amount)] if amount is not None else parts(d, mode)
    first = None
    for lo, hi, q in ranges:
        selected = []
        for r in pool:
            item = possible(r[3:], d, mode, q, kept, ref, horizontal)
            if item:
                selected.append((r, item))
        count = distinct(r for r, _ in selected)
        lines.append(f'{label(lo, hi)}    orders {len(selected)}    comparisons {count}')
        if selected and first is None:
            first = lo, lo == hi
        if amount is not None:
            for r, item in selected[:limit]:
                lines.extend(describe(r, d, item, kept, ref))
    if mode != 'fixed' and amount is None:
        if first is None:
            lines.append('No conflict for any allowed lag bound.')
        else:
            op = '≥' if first[1] else '>'
            lines.append(f'Conflict for lag bound {op} {first[0]} µm.')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm')
    parser.add_argument('--mode', choices=MODES, default='fixed')
    parser.add_argument('--amount', type=F, help='signed λ in fixed mode, otherwise ν in µm')
    parser.add_argument('--keep', choices=STARTS, default='none')
    parser.add_argument('--reference', choices=REFERENCES, default='none', help='where to retain gap equality')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='position')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.mode, args.amount, args.keep, args.reference,
                      args.problem, args.measurement, args.horizontal, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
