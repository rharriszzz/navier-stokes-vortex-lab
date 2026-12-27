"""R417. Exact affine envelope and marked witnesses for unequal reference shifts."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_baseline import fields
from .ring_baseline_check import selections
from .ring_components import Axis
from .ring_hidden import PATTERNS
from .ring_movements_check import vector
from .ring_origin import value
from .ring_origin_check import REGIONS
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_unequal import (Case, FINE, KEPT, MODES, best, cases, formula, plans,
                            regions, threshold, witness)
from .ring_unequal_inputs import recover

OPTIONS=tuple(product(MODES,KEPT,(False,True)))


def pairs(lines):
    return vector(f'{p.c},{p.m}' for p in lines)


def inputs(geo,mode,kept,gaps):
    return Case(geo['family'],geo['df'],geo['db'],mode,kept,gaps)


def observation(drawing,d,p):
    z=(0,0,0,-1,1)
    def mark(v):
        return (v-p.phase+d/2)//d
    return tuple(mark(z[i])-mark(-s) for i,s in zip(divmod(drawing,5),p[1:],strict=True))


def verify(d,r,c,geo,item):
    path,a,b=item
    require(c.mode=='separate' or a[1:]==b[1:], 'different shifts')
    data={}
    for side,p,cell,cross in zip('ab',(a,b),c.family,(path[:2],path[2:4]),strict=True):
        require(0<=p.phase<d and max(map(abs,p[1:]))<=r,'inadmissible placement')
        require(Axis.at(d,p.phase)==PATTERNS[cell], 'incorrect outline')
        data['phase_'+side]=p.phase
        for axis,s,n,target in zip(('f','b'),p[1:],cross,path[4:],strict=True):
            actual=Axis.at(d,(p.phase+s)%d)
            observed=next(j for j,axis_cell in PATTERNS.items() if axis_cell==actual)
            require(not c.gaps or target==observed, 'reference gaps')
            require(n==(d/2-p.phase)//d-(d/2-p.phase-s)//d,'reference index')
            data['s'+axis+'_'+side]=s
            data['gaps_'+axis+'_'+side]=value(observed,'gaps')
    for stage in ('start','end'):
        u,v=(observation(geo[stage+'_'+side],d,p) for side,p in zip('ab',(a,b),strict=True))
        require(fields(u,c.kept)==fields(v,c.kept),'starting or reversed observation')
        data[stage+'_a'],data[stage+'_b']=vector(u),vector(v)
    require(a.facing!=a.far or b.facing!=b.far,'common displacement should separate')
    return data


def certificates(tables,geometry):
    lookup={}
    for num,c in enumerate(cases(),1):
        lookup[c]=num
        geos=[g for g in geometry if inputs(g,c.mode,c.kept,c.gaps)==c]
        require(geos,'missing geometry')
        tables['cases'].append(dict(case_id=num, family=c.family, df=c.df, db=c.db, need=c.need,
            mode=c.mode, kept=c.kept, gaps=int(c.gaps), geometries=vector(g['geometry'] for g in geos),
            orders=vector(sorted(int(n) for g in geos for n in g['orders'].split()))))
        links={}
        for rule in plans(c):
            idx=len(tables['paths'])+1
            links[rule.path]=idx
            tables['paths'].append(dict(path=idx, case_id=num, **rule.path._asdict(),
                                        strict=pairs(rule.strict), lower=pairs(rule.lower)))
        for lo,hi,x in regions(c):
            v=best(c,x)
            formula_line=formula(c,x)
            require((v is None)==(formula_line is None),'formula availability')
            d=1/(1+x)
            row=dict(case_id=num, lower=lo, upper=hi, singleton=int(lo==hi), x=x, delta=d)
            if v is not None:
                y,line,path=v
                require(0<=y==formula_line(x) and (lo==hi or line==formula_line),'formula line')
                require(witness(c,d,d*y) is None,'open endpoint admitted')
                for radius in ((y*d+d/2)/2,d/2):
                    proof=witness(c,d,radius)
                    require(proof is not None and proof[0]==path,'path witness')
                    for geo in geos:
                        verify(d,radius,c,geo,proof)
            else:
                require(witness(c,d,d/2) is None,'unexpected match')
            row.update(path=links[v[2]] if v else None, constant=v[1].c if v else None,
                       slope=v[1].m if v else None, infimum=d*v[0] if v else None,
                       attained=0 if v else None)
            tables['envelope'].append(row)
    return lookup


def ranges(thresholds,d):
    edges=sorted({F(0),d/2,*(v for v in thresholds if v is not None)})
    last=F(0)
    for n in edges:
        if last<n:
            yield last,n,(last+n)/2
        yield n,n,n
        last=n


def evaluate(tables,geometry,lookup):
    masks=set()
    for (region,d),(mode,kept,gaps) in product(REGIONS,OPTIONS):
        jobs=[inputs(g,mode,kept,gaps) for g in geometry]
        limits=[threshold(c,d) for c in jobs]
        for lo,hi,r in ranges(limits,d):
            num=len(tables['results'])+1
            found=[]
            for g,c,bound in zip(geometry,jobs,limits,strict=True):
                item=witness(c,d,r)
                require(bool(item)==(bound is not None and r>bound),'radius')
                if item is None:
                    continue
                found.append(g['geometry'])
                checked=verify(d,r,c,g,item)
                tables['witnesses'].append(dict(row=num,case_id=lookup[c],geometry=g['geometry'],
                                                  **checked))
            require(not found or (FINE<d<1 and r>0),'controls')
            masks.add(tuple(found))
            tables['results'].append(dict(row=num, region=region, delta=d, mode=mode, kept=kept,
                gaps=int(gaps), lower=lo, upper=hi, singleton=int(lo==hi), radius=r,
                geometries=vector(found)))
    return masks


def narrow(tables,geometry):
    geo,=[r for r in geometry if r['geometry']==1425]
    eps=F(1,1000)
    for d,(mode,kept,gaps) in product((F(3,4),F(4,5),F(9,10)),OPTIONS):
        c=inputs(geo,mode,kept,gaps)
        first=threshold(c,d)
        amounts={F(0),eps,d/2,F(1,10),F(101,1000)}
        if first:
            amounts.update((first-eps,first,first+eps))
        for r in sorted(amounts):
            item=witness(c,d,r)
            row=dict(delta=d, mode=mode, kept=kept, gaps=int(gaps), infimum=first,
                     radius=r, conflict=int(bool(item)))
            for side in 'ab':
                for k in ('phase','sf','sb','gaps_f','gaps_b','start','end'):
                    row[k+'_'+side]=None
            if item:
                row.update(verify(d,r,c,geo,item))
            tables['narrow'].append(row)


def build(orders,summary,geometry):
    tables=defaultdict(list)
    lookup=certificates(tables,geometry)
    masks=evaluate(tables,geometry,lookup)
    selections(tables,orders,summary,masks)
    narrow(tables,geometry)
    require(len(tables['cases'])==32 and len(tables['paths'])==520 and
            len(tables['envelope'])==400 and len(masks)==3,'case inventory')
    return tables


def run(folder: Path):
    tables=build(*recover())
    folder.mkdir()
    for name,items in tables.items():
        write_csv(folder/(name+'.csv'),items)
        print(name,len(items))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    run(parser.parse_args().folder)
