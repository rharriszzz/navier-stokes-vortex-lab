"""How much does preserving the starting vertical position tell us?"""
import argparse
from fractions import Fraction as F

from .ring_alignment import HORIZONTAL, validate
from .ring_alignment_query import inventory
from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_baseline import (KEPT, MODES, check_amount, differences, fields, first,
                            match, parts, starting)
from .ring_components import Axis, Grid
from .ring_origin import value
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_vertical_query import distinct


def requirements(item):
    (case,width,n,i,j,k,l),fam,_,_ = item
    return fam,differences(i,k,fam)


def details(item,d,pair,kept):
    (case,width,n,i,j,k,l),family,x1,x2 = item
    lines = [f'{case.title()} {width} mm    order {n}    {family}']
    for p,x,a,b in zip(pair,(x1,x2),(i,k),(j,l),strict=True):
        grid=Grid(x,Axis.at(d,p.phase))
        before=starting(a,p)
        lines.append(f'  {a} → {b}    x {x.sample(d)}    z {p.phase}    shift {p.shift}    '
                     f'gaps {value(p.target,"gaps")}    start {before}    retained {fields(before,kept)}'
                     f'    steps {grid.movement(a,b)}')
    return lines


def query(d,kept='difference',gaps=False,mode='common',amount=None,problem='pairs',
          measurement='combined',horizontal='hidden',site=None,order=None,limit=1):
    validate(d)
    if mode not in MODES or kept not in KEPT or type(gaps) is not bool:
        raise ValueError('invalid observation or shift mode')
    if amount is not None:
        check_amount(d,mode,amount)
    if limit<0:
        raise ValueError('expected a nonnegative example limit')
    rows=select(DOCS/'r405',problem,measurement,site)
    if order is not None:
        rows=[r for r in rows if r[2]==str(order)]
        if not rows:
            raise ValueError('order outside selection')
    lines=[f'{problem} · {measurement} · spacing {d} µm · x {horizontal} · eligible orders {len(rows)}',
           f'{mode} · start {kept} · gaps {"kept" if gaps else "omitted"}']
    if not rows:
        return lines+['No signed circulation link on this map.']
    items=inventory(rows,problem,horizontal)
    cases={requirements(item) for item in items}
    if mode!='fixed':
        edges=[first(d,mode,*job,kept,gaps) for job in cases]
        onset=min((v for v in edges if v is not None),key=lambda v:(v[0],not v[1]),default=None)
        if onset is None:
            return lines+['No conflict at any allowed radius.']
        sign='≥' if onset[1] else '>'
        lines.append(f'Conflict for radius {sign} {onset[0]} µm.')
    zones=parts(d,mode) if amount is None else [(amount,amount,amount)]
    for lo,hi,x in zones:
        possible={job:match(d,mode,x,*job,kept,gaps) for job in cases}
        hits=[item for item in items if possible[requirements(item)]]
        text=f'{len(hits)} orders    {distinct(row for row,*_ in hits)} comparisons'
        lines.append(f'{label(lo,hi)} µm    {text}')
        if amount is not None:
            for item in hits[:limit]:
                lines.extend(details(item,d,possible[requirements(item)],kept))
    return lines


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm')
    parser.add_argument('--keep', choices=KEPT, default='difference')
    parser.add_argument('--gaps', action='store_true')
    parser.add_argument('--mode', choices=MODES, default='common')
    parser.add_argument('--amount', type=F, help='signed s or bound ρ in µm, default all')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position','combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME','WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args=parser.parse_args()
    try:
        lines=query(args.increment,args.keep,args.gaps,args.mode,args.amount,args.problem,
                    args.measurement,args.horizontal,args.map,args.order,args.limit)
    except (ValueError,ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines,sep='\n')


if __name__=='__main__':
    main()
