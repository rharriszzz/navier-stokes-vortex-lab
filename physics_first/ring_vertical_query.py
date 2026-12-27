"""Compare saved vertical changes to 1.5 µm, using only the R405 order archive."""
import argparse
from fractions import Fraction as F
from functools import cache

from .ring_arrows_query import DOCS, arrows_text
from .ring_components import Grid, choices
from .ring_components_query import arc
from .ring_rounding_query import select
from .ring_vertical import LAYOUTS, RULES, large, region_index


def readings(orders, d, axis, rule, layout, keep_signs):
    """Read the marked movements directly. Horizontal signs are phase invariant."""
    grid = Grid(choices(d, F(0))[0], axis)

    @cache
    def record(i, j):
        v = grid.movement(i, j)
        signs = tuple((x > 0)-(x < 0) for x in v)
        magnitudes = tuple(d*abs(x) for x in v[1::2])
        bits = ''.join(str(int(large(x, rule))) for x in magnitudes)
        return signs, magnitudes, bits if layout == 'separate' else max(bits)

    for item in orders:
        i, j, k, l = item[-4:]
        a, b = record(i, j), record(k, l)
        matched = a[2] == b[2] and (not keep_signs or a[0] == b[0])
        yield item, a, b, matched


def distinct(items):
    return len({(name, w, i, j, min(k, l), max(k, l)) for name, w, n, i, j, k, l in items})


def query(d, z=None, rule='strict', layout='either', keep_signs=True, problem='pairs',
          measurement='combined', site=None, limit=1, order=None):
    region_index(d)
    if rule not in RULES or layout not in LAYOUTS or limit < 0:
        raise ValueError('expected a known rule and layout and a nonnegative limit')
    axes = choices(d, z)
    rows = select(DOCS/'r405', problem, measurement, site)
    kept = 'all directions' if keep_signs else 'directions ignored'
    lines = [f'{problem} · {measurement} · {d} µm · {rule} · {layout} · {kept}']
    if order is not None:
        rows = [row for row in rows if row[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    if not rows:
        return lines + ['No signed circulation link on this map.']
    union = set()
    for axis in axes:
        hits, examples = [], []
        for row, a, b, matched in readings(rows, d, axis, rule, layout, keep_signs):
            if matched:
                hits.append(row)
            if order is not None or matched and len(examples) < limit:
                examples.append((row, a, b, matched))
        union.update(hits)
        phase = arc(axis, d) if z is None else str(z)
        lines.append(f'z {phase} µm    matching orders {len(hits)} of {len(rows)}'
                     f'    distinct comparisons {distinct(hits)}')
        for (site_name, w, n, i, j, k, l), a, b, matched in examples:
            verdict = 'match' if matched else 'distinguished'
            lines.append(f'  {site_name.title()} {w} mm    order {n}    {verdict}')
            for p, q, (s, (f, far), bits) in ((i, j, a), (k, l, b)):
                lines.append(f'  {p} → {q}    {arrows_text(s)}    |Δz| ({f}, {far}) µm    flag {bits}')
    if len(axes) > 1:
        lines.append(f'Any phase    matching orders {len(union)}    distinct comparisons {distinct(union)}')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='µm, decimal or fraction')
    parser.add_argument('--z', type=F, help='one vertical phase in µm, default all')
    parser.add_argument('--rule', choices=RULES, default='strict')
    parser.add_argument('--layout', choices=LAYOUTS, default='either')
    parser.add_argument('--no-signs', action='store_true')
    parser.add_argument('--problem', choices=('pairs', 'original'), default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--limit', type=int, default=1, help='examples per phase range')
    parser.add_argument('--order', type=int, help='inspect one order even if distinguished')
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.z, args.rule, args.layout, not args.no_signs,
                      args.problem, args.measurement, args.map, args.limit, args.order)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
