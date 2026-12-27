"""First bound and examples when the two reference centers need not shift together."""
import argparse
from fractions import Fraction as F

from .ring_alignment import HORIZONTAL, validate
from .ring_alignment_query import inventory
from .ring_anchors import PROBLEMS
from .ring_arrows_query import DOCS
from .ring_baseline import differences, fields
from .ring_components import Axis, Grid
from .ring_origin_query import label
from .ring_rounding_query import select
from .ring_unequal import Case, KEPT, MODES, threshold, witness
from .ring_vertical_query import distinct


def requirement(item,mode,kept,gaps):
    (_,_,_,i,_,k,_),family,_,_=item
    return Case(family,*differences(i,k,family),mode,kept,gaps)


def describe(item,case,d,r):
    (site,width,number,i,j,k,l),family,x1,x2=item
    path,a,b=witness(case,d,r)
    lines=[f'{site.title()} {width} mm    order {number}    {family}']
    for p,x,start,end,cross in zip((a,b),(x1,x2),(i,k),(j,l),(path[:2],path[2:4]),strict=True):
        grid=Grid(x,Axis.at(d,p.phase))
        counts=tuple(grid.positions[n][1]+v for n,v in zip(divmod(start,5),cross,strict=True))
        refs=[Axis.at(d,(p.phase+s)%d) for s in p[1:]]
        readings=' '.join(f'{axis.negative}+{axis.positive}' for axis in refs)
        lines.append(f'  {start} → {end}    x {x.sample(d)}    z {p.phase}    '
                     f'shifts {p.facing} {p.far}    gaps {readings}')
        lines.append(f'  start {counts}    retained {fields(counts,case.kept)}    '
                     f'steps {grid.movement(start,end)}')
    return lines


def query(d,mode='common',kept='both',gaps=True,radius=None,problem='pairs',
          measurement='combined',horizontal='hidden',site=None,order=None,limit=1):
    validate(d,e=F(0) if radius is None else radius)
    if mode not in MODES or kept not in KEPT or type(gaps) is not bool:
        raise ValueError('invalid shifts or observation')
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
    jobs=[(item,requirement(item,mode,kept,gaps)) for item in inventory(rows,problem,horizontal)]
    rules={c:threshold(c,d) for _,c in jobs}
    changes=sorted({v for v in rules.values() if v is not None})
    if not changes:
        return lines+['No conflict at any allowed radius.']
    lines.append(f'Conflict for radius > {changes[0]} µm.')
    if radius is None:
        ranges=[(0,changes[0]),*zip(changes,changes[1:]+[F(d)/2])]
    else:
        ranges=[(radius,radius)]
    for left,right in ranges:
        block=[(item,c) for item,c in jobs if rules[c] is not None and rules[c]<right]
        zone=label(left,right) if left==right else ('[' if right==changes[0] else '(')+f'{left}, {right}]'
        n=distinct(item[0] for item,_ in block)
        lines.append(f'{zone} µm    {len(block)} orders    {n} comparisons')
        if radius is not None:
            for item,c in block[:limit]:
                lines.extend(describe(item,c,d,radius))
    return lines


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='δ in µm')
    parser.add_argument('--keep', choices=KEPT, default='both')
    parser.add_argument('--omit-gaps', action='store_true')
    parser.add_argument('--mode', choices=MODES, default='common')
    parser.add_argument('--radius', type=F, help='ρ in µm, default all')
    parser.add_argument('--horizontal', choices=HORIZONTAL, default='hidden')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position','combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME','WIDTH_MM'))
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1)
    args=parser.parse_args()
    try:
        lines=query(args.increment,args.mode,args.keep,not args.omit_gaps,args.radius,args.problem,
                    args.measurement,args.horizontal,args.map,args.order,args.limit)
    except (ValueError,ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines,sep='\n')


if __name__=='__main__':
    main()
