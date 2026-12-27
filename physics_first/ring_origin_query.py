"""Read a conflict at a different reference origin, in exact µm and signed steps."""
import argparse
from fractions import Fraction as F

from .ring_alignment import HORIZONTAL
from .ring_alignment_query import count, hits, inventory
from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_components import Axis, Grid
from .ring_origin import (FAMILIES, FIELDS, MODES, PATTERNS, bounds, intervals,
                          solve, state, validate, value)
from .ring_rounding_query import select


def label(lo,hi):
    return '{'+str(lo)+'}' if lo==hi else f'({lo}, {hi})'


def describe(item, d, solution, observation):
    (case, width, number, i, j, k, l), family, x1, x2 = item
    reading = observation if observation is not None else min(solution[family])
    pair = solution[family][reading]
    lines = [f'{case.title()} {width} mm    order {number}    {family}    observed {reading}']
    for x, p, a, b in zip((x1,x2), pair, (i,k), (j,l), strict=True):
        grid = Grid(x,Axis.at(d,p.phase))
        lines.append(f'  {a} → {b}    x {x.sample(d)}    z {p.phase}    shift {p.shift}    '
                     f'reference {p.at_reference(d)}    gaps {value(p.target,"gaps")}    '
                     f'steps {grid.movement(a,b)}')
    return lines


def query(d, field='gaps', mode='fixed', amount=None, observation=None, problem='pairs',
          measurement='combined', horizontal='hidden', site=None, order=None, limit=1):
    validate(d)
    if mode not in MODES or field not in FIELDS:
        raise ValueError('unknown shift mode or reference')
    if observation is not None and observation not in {value(k,field) for k in PATTERNS}:
        raise ValueError('expected a reference value from the three conflict patterns')
    if limit < 0:
        raise ValueError('example limit must be nonnegative')
    if amount is not None:
        solve(d,field,mode,amount)
    rows = select(DOCS/'r405',problem,measurement,site)
    if order is not None:
        rows = [r for r in rows if r[2]==str(order)]
        if not rows:
            raise ValueError('order outside selection')
    inv = inventory(rows, problem, horizontal)
    lines = [f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · eligible orders {len(rows)}',
             f'{mode} · {field} · requested {observation if observation is not None else "any"}']
    if not rows:
        return lines+['No signed circulation link on this map.']
    parts = intervals(d) if mode=='fixed' else bounds(d)
    if amount is not None:
        parts = [(amount, amount, amount)]
    for lo,hi,a in parts:
        solution = solve(d,field,mode,a)
        key = state(solution,observation)
        active = {family for _, family, *_ in inv}
        readings = []
        for f in FAMILIES:
            values = [v for v in sorted(solution[f]) if observation in (None,v)] if f in active else []
            if values:
                readings.append(f+'['+', '.join(values)+']')
        lines.append(f'{label(lo,hi)} µm    {count(inv,key)}    '+(' '.join(readings) or 'none'))
        if amount is not None:
            for item in hits(inv,key)[:limit]:
                lines.extend(describe(item,d,solution,observation))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm')
    parser.add_argument('--reference', choices=FIELDS, default='gaps')
    parser.add_argument('--mode', choices=MODES, default='fixed')
    parser.add_argument('--amount', type=F, help='fixed shift s or bound ρ in µm, default all')
    parser.add_argument('--observed', help='e.g. 1+2 for ordered gaps, 0 or 1 for equality')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position','combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME','WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.reference, args.mode, args.amount, args.observed,
                      args.problem, args.measurement, args.horizontal, args.map, args.order, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines,sep='\n')


if __name__=='__main__':
    main()
