"""Which explanations fit one vertical offset report with a closed circular bound?"""
import argparse
from fractions import Fraction as F

from .ring_alignment import HORIZONTAL, STATES, onset, radii, reports, state, validate, witness
from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_components import Grid, choices
from .ring_hidden import EXAMPLE, grid_pairs, name
from .ring_hidden_query import possible
from .ring_rounding_query import select
from .ring_vertical_query import distinct


def inventory(rows, problem, horizontal):
    """Recover all ambiguous orders independently from R405 inside the open spacing range."""
    if horizontal not in HORIZONTAL:
        raise ValueError('choose known or hidden horizontal alignment')
    x = F(0) if horizontal == 'known' else None
    pairs = grid_pairs(EXAMPLE, xa=x, xb=x)
    found = []
    for row, grids in possible(rows, pairs, EXAMPLE, problem, 'none', 'full'):
        family, = {name(a,EXAMPLE)[1]+name(b,EXAMPLE)[1] for a,b in grids}
        g, h = grids[0]
        found.append((row, family, g.x, h.x))
    return found


def hits(inv, status):
    return [item for item in inv if item[1] in STATES[status]]


def count(inv, status):
    valid = hits(inv,status)
    return f'{len(valid)} orders    {distinct(r for r,*_ in valid)} comparisons'


def details(item, d, q, e, horizontal):
    (case, width, number, i, j, k, l), family, x1, x2 = item
    lines = [f'{case.title()} {width} mm    order {number}    {family}']
    for axis, key, p, end in ((x1,family[0],i,j), (x2,family[1],k,l)):
        z = witness(d,q,e,key)
        x = F(0) if horizontal=='known' else axis.sample(d)
        grid = Grid(choices(d,x)[0],choices(d,z)[0])
        lines.append(f'  {p} → {end}    x {x}    z {z} µm    steps {grid.movement(p,end)}')
    return lines


def query(d, q=None, e=None, problem='pairs', measurement='combined', horizontal='hidden',
          site=None, order=None, limit=1):
    if limit < 0:
        raise ValueError('expected a nonnegative example limit')
    if q is None and e is None:
        q = F(0)
    validate(d, F(0) if q is None else q, F(0) if e is None else e)
    rows = select(DOCS/'r405',problem,measurement,site)
    if order is not None:
        rows = [r for r in rows if r[2]==str(order)]
        if not rows:
            raise ValueError('order outside selection')
    inv = inventory(rows, problem, horizontal)
    lines = [f'{problem} · {measurement} · {d} µm · x {horizontal} · eligible orders {len(rows)}']
    if not rows:
        return lines+['No signed circulation link on this map.']
    if q is None:
        lines.append(f'Uncertainty {e} µm    reports modulo {d} µm')
        for lo, hi, label in reports(d,e):
            lines.append(f'  q ({lo}, {hi}]    {label}    {count(inv,label)}')
        return lines
    threshold = onset(d, q, {pair for _,pair,*_ in inv})
    if threshold is None:
        return lines+[f'Report {q} µm    No conflict at any allowed uncertainty.']
    symbol = '≥' if threshold.included else '>'
    lines.append(f'Report {q} µm    A conflict is possible for ε {symbol} {threshold.bound} µm.')
    if e is None:
        for lo,hi,single,label in radii(d,q):
            region = '{'+str(lo)+'}' if single else f'({lo}, {hi})'
            lines.append(f'  ε {region}    {label}    {count(inv,label)}')
    else:
        label = state(d,q,e)
        lines.append(f'Uncertainty {e} µm    {label}    {count(inv,label)}')
        for item in hits(inv,label)[:limit]:
            lines.extend(details(item,d,q,e,horizontal))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm, decimal or fraction')
    parser.add_argument('--reported', type=F, help='q in [0, δ), default all if uncertainty supplied')
    parser.add_argument('--uncertainty', type=F, help='ε in [0, δ/2], default all')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position','combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME','WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='examples at fixed q and ε')
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.reported, args.uncertainty, args.problem,
                      args.measurement, args.horizontal, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines,sep='\n')


if __name__ == '__main__':
    main()
