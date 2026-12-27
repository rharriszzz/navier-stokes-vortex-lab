"""Which records can match with bounds on both center shifts and their difference?"""
import argparse
from fractions import Fraction as F

from .ring_alignment import HORIZONTAL, validate
from .ring_alignment_query import inventory
from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_baseline import fields
from .ring_components import Axis, Grid
from .ring_mismatch import bounds, check, witness
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_unequal import KEPT, MODES
from .ring_unequal_query import requirement
from .ring_vertical_query import distinct


def describe(item, case, d, r, m):
    (site, width, number, i, j, k, l), family, x1, x2 = item
    path, a, b = witness(case, d, r, m)
    lines = [f'{site.title()} {width} mm    order {number}    {family}']
    for p, x, start, end, cross in zip((a, b), (x1, x2), (i, k), (j, l),
                                        (path[:2], path[2:4]), strict=True):
        grid = Grid(x, Axis.at(d, p.phase))
        counts = tuple(grid.positions[t][1]+n for t, n in zip(divmod(start, 5), cross, strict=True))
        refs = [Axis.at(d, (p.phase+s) % d) for s in p[1:]]
        readings = ' '.join(f'{axis.negative}+{axis.positive}' for axis in refs)
        lines.append(f'  {start} → {end}    x {x.sample(d)}    z {p.phase}    '
                     f'shifts {p.facing} {p.far}    difference {p.facing-p.far}    gaps {readings}')
        lines.append(f'  start {counts}    retained {fields(counts, case.kept)}    '
                     f'steps {grid.movement(start, end)}')
    return lines


def query(d, mode='separate', kept='both', gaps=True, radius=None, mismatch=None,
          problem='pairs', measurement='combined', horizontal='hidden', site=None,
          order=None, limit=1):
    validate(d)
    r = F(d)/2 if radius is None else radius
    check(d, r, F(0) if mismatch is None else mismatch)
    if mode not in MODES or kept not in KEPT or type(gaps) is not bool:
        raise ValueError('invalid shifts or observation')
    if limit < 0:
        raise ValueError('expected a nonnegative example limit')
    rows = select(DOCS/'r405', problem, measurement, site)
    if order is not None:
        rows = [v for v in rows if v[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · eligible orders {len(rows)}',
             f'{mode} · start {kept} · gaps {"kept" if gaps else "omitted"} · radius {r} µm']
    if not rows:
        return lines + ['No signed circulation link on this map.']
    jobs = [(t, requirement(t, mode, kept, gaps)) for t in inventory(rows, problem, horizontal)]
    rules = {c: bounds(c, d) for _, c in jobs}
    for v in sorted({v for v in rules.values() if v}):
        n = sum(rules[c] == v for _, c in jobs)
        subject = "1 order needs" if n == 1 else f'{n} orders need'
        lines.append(f'{subject} radius > {v.radius} µm and mismatch > {v.mismatch} µm.')
    changes = sorted({v.mismatch for v in rules.values() if v and r > v.radius})
    if not changes:
        return lines + ['No conflict at this radius, for any allowed mismatch.']
    if mismatch is None:
        ranges = [(0, changes[0]), *zip(changes, changes[1:]+[d])]
    else:
        ranges = [(mismatch, mismatch)]
    for left, right in ranges:
        block = [(t, c) for t, c in jobs if rules[c] and rules[c].admits(r, right)]
        zone = label(left, right) if left == right else ('[' if right == changes[0] else '(')+f'{left}, {right}]'
        n = distinct(t[0] for t, _ in block)
        lines.append(f'{zone} µm mismatch    {len(block)} orders    {n} comparisons')
        if mismatch is not None:
            for t, c in block[:limit]:
                lines.extend(describe(t, c, d, r, mismatch))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm')
    parser.add_argument('--radius', type=F, help='bound ρ in µm on each shift, default δ/2')
    parser.add_argument('--mismatch', type=F, help='difference bound η in µm, default all')
    parser.add_argument('--keep', choices=KEPT, default='both')
    parser.add_argument('--omit-gaps', action='store_true')
    parser.add_argument('--mode', choices=MODES, default='separate')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.mode, args.keep, not args.omit_gaps,
                      args.radius, args.mismatch, args.problem, args.measurement,
                      args.horizontal, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
