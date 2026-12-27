"""R416. Starting mark differences for every isolated movement conflict."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from types import SimpleNamespace

from .ring_alignment import FINE, STATES
from .ring_baseline import (KEPT, MODES, PATTERNS, differences, fields, first, levels,
                            match, parts, starting)
from .ring_baseline_inputs import recover
from .ring_components import Axis, Grid
from .ring_hidden_check import certificate
from .ring_movements_check import vector
from .ring_origin import solve, state, value
from .ring_origin_check import REGIONS
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_vertical_check import counts

SELECTIONS = tuple(product(KEPT,(False,True)))


def geometry(tables,orders):
    cases = {}
    for o in orders:
        key = o['geometry']
        item = tuple(o[k] for k in ('start_a','end_a','start_b','end_b','family'))
        require(cases.setdefault(key,item)==item, 'drawing identity')
    result = {}
    for n,(i,j,k,l,fam) in sorted(cases.items()):
        delta = differences(i,k,fam)
        require(delta==differences(j,l,fam), 'reversed start')
        a,b = levels(i,fam[0]),levels(k,fam[1])
        require(delta[0]-delta[1] in (-2,-1), 'relative starting count')
        same = [o for o in orders if o['geometry']==n]
        tables['geometry'].append(dict(geometry=n, family=fam, start_a=i, end_a=j, start_b=k, end_b=l,
            facing_a=a[0], far_a=a[1], facing_b=b[0], far_b=b[1], df=delta[0], db=delta[1],
            difference=delta[0]-delta[1], orders=vector(o['number'] for o in same),
            known_x=sum(o['known_x'] for o in same), signed=sum(o['circulation_link'] is not None for o in same)))
        result[n] = (fam,delta)
    return result


def edge(d,x):
    if x==0:
        return '0'
    magnitude = abs(x)
    w = 1-d
    if magnitude==d/2:
        label = 'h'
    elif magnitude==w:
        label = 'w'
    else:
        require(magnitude==min(3*d-2,2*w), 'unexpected breakpoint')
        label = 'u'
    return ('-' if x<0 else '')+label


def check_witness(d,m,r,geo,where,kept,gaps):
    p,q = where
    require(m=='separate' or p.shift==q.shift, 'common reference')
    require(not gaps or p.target==q.target, 'reference gap counts')
    row = {}
    for side,o,cell in zip('ab',where,geo['family'],strict=True):
        z,s = o.phase,o.shift
        require((s==r if m=='fixed' else abs(s)<=r), 'reference shift')
        require(Axis.at(d,z)==PATTERNS[cell] and Axis.at(d,(z+s)%d)==PATTERNS[o.target], 'cell')
        origin = (-z+d/2)//d - (-s-z+d/2)//d
        require(origin==o.crossing, 'center mark')
        row['phase_'+side], row['shift_'+side] = z,s
        row['gaps_'+side],row['crossing_'+side] = value(o.target,'gaps'),o.crossing
        row['start_'+side] = vector(starting(geo['start_'+side],o))
        row['end_'+side] = vector(starting(geo['end_'+side],o))
    for key in ('start','end'):
        a,b = (fields(starting(geo[key+'_'+side],o),kept) for side,o in zip('ab',where,strict=True))
        require(a==b, 'observation or reversal mismatch')
    return row


def selections(tables,orders,summary,selections):
    overall = {}
    for group in summary:
        meta = {k:group[k] for k in ('problem','case','width_mm','measurement','horizontal',
                                      'eligible_orders','eligible_comparisons')}
        pool = [o for o in orders if o['problem']==meta['problem'] and
                (meta['case']=='all' or (o['case'],o['width_mm'])==(meta['case'],meta['width_mm']))
                and (meta['measurement']=='position' or o['circulation_link'] is not None)
                and (meta['horizontal']=='hidden' or o['known_x'])]
        require(len(pool)==group['full_orders'], 'unreported baseline')
        for mask in sorted(selections):
            chosen = [o for o in pool if o['geometry'] in mask]
            entries = [SimpleNamespace(**o) for o in chosen]
            row = dict(**meta, geometries=vector(mask), **counts(entries), **certificate(entries),
                maps=len({(o['case'],o['width_mm']) for o in chosen}),
                status=('no link' if not meta['eligible_orders'] else 'match' if chosen else 'separated'),
                example_order=min((o['number'] for o in chosen),default=None))
            tables['groups'].append(row)
            if meta['case']=='all' and meta['problem']=='pairs':
                overall[meta['measurement'],meta['horizontal'],vector(mask)] = row
    for row in tables['results']:
        for h,m,k in [('hidden','position','hidden'),('known','position','known'),
                      ('hidden','combined','signed')]:
            prior=overall[m,h,row['geometries']]
            row[k],row[k+'_disjoint'] = prior['comparisons'],prior['disjoint']
        require(overall['combined','known',row['geometries']]['orders']==row['signed'], 'Narrow x')


def results(tables,items):
    masks = set()
    raw = {r['geometry']:r for r in tables['geometry']}
    for (region,d),mode in product(REGIONS,MODES):
        for lo,hi,x in parts(d,mode):
            meta = dict(region=region,delta=d,mode=mode,left=edge(d,lo),right=edge(d,hi),
                        lower=lo,upper=hi,singleton=int(lo==hi),sample=x)
            for kept,g in SELECTIONS:
                row = len(tables['results'])+1
                found = []
                for n,(fam,delta) in items.items():
                    witness=match(d,mode,x,fam,delta,kept,g)
                    if kept=='none':
                        old = solve(d,'gaps' if g else 'none',mode,x%d if mode=='fixed' else x)
                        require(bool(witness)==(fam in STATES[state(old)]), 'R415 control')
                    if witness:
                        found.append(n)
                        checked=check_witness(d,mode,x,raw[n],witness,kept,g)
                        tables['witnesses'].append(dict(row=row,geometry=n,**checked))
                require(not found or kept not in ('both','difference'), 'relative count')
                masks.add(tuple(found))
                tables['results'].append(dict(row=row,**meta,kept=kept,gaps=int(g),geometries=vector(found)))
        if mode!='fixed':
            for (n,(family,delta)),(kept,g) in product(items.items(),SELECTIONS):
                answer=first(d,mode,family,delta,kept,g)
                radius,closed = answer if answer else (None,None)
                tables['onsets'].append(dict(region=region,delta=d,mode=mode,geometry=n,kept=kept,
                    gaps=int(g),limit=edge(d,radius) if answer else None,lower=radius,
                    attained=int(closed) if answer else None))
    return masks


def narrow(tables):
    d = F(4,5)
    eps = F(1,1000)
    geo, = [v for v in tables['geometry'] if v['geometry']==1425]
    for mode in MODES:
        samples=(0,eps,F(1,5),F(1,5)+eps,F(3,10),d/2)
        if mode=='fixed':
            samples=tuple(-x for x in reversed(samples[1:]))+samples
        for x,(k,g) in product(samples,SELECTIONS):
            pair=match(d,mode,x,'AB',(-1,0),k,g)
            row=dict(delta=d,mode=mode,amount=x,kept=k,gaps=int(g),conflict=int(bool(pair)))
            for side in 'ab':
                for key in ('phase','shift','gaps','crossing','start','end'):
                    row[key+'_'+side]=None
            if pair:
                row.update(check_witness(d,mode,x,geo,pair,k,g))
                for start,p in zip((15,0),pair,strict=True):
                    require(Grid(PATTERNS['A'],PATTERNS[p.cell]).movement(start,23)==(0,2,0,-1),'Narrow')
            tables['narrow'].append(row)


def build(orders,summary):
    tables=defaultdict(list)
    items=geometry(tables,orders)
    masks=results(tables,items)
    require(len(items)==6 and len(masks)==8, 'movement patterns')
    selections(tables,orders,summary,masks)
    narrow(tables)
    return tables


def run(folder: Path):
    tables=build(*recover())
    folder.mkdir()
    for name,data in tables.items():
        write_csv(folder/(name+'.csv'),data)
        print(name,len(data))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    run(parser.parse_args().folder)
