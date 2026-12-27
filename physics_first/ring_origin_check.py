"""R415. Complete fixed and bounded reference offsets for hidden movement conflicts."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

from .ring_components import Axis, Grid
from .ring_movements_check import vector
from .ring_origin import (FAMILIES, FIELDS, FINE, MODES, PATTERNS, bounds, changes,
                          intervals, reach, solve, state, value)
from .ring_origin_inputs import recover
from .ring_radius import require
from .ring_thresholds import write_csv

REGIONS = (
    ('fine', F(2,3)), ('low', F(7,10)), ('thirds', F(3,4)), ('middle', F(39,50)),
    ('half', F(4,5)), ('high', F(9,10)), ('unit', F(1)))


def edge(d, s):
    w = 1-d
    if not FINE < d < 1:
        return '0' if s == 0 else 'd' if s == d else 'h'
    terms = {'0': 0, 'w': w, '2w': 2*w, 'L': d-2*w, 'd-w': d-w, 'h': d/2, 'd': d}
    label = '='.join(k for k,v in terms.items() if v==s)
    require(bool(label), 'unknown boundary')
    return label


def inventory(tables, orders, states, summaries):
    fields = ('problem', 'case', 'width_mm', 'measurement', 'horizontal')
    old = {tuple(row[k] for k in fields): row for row in summaries}
    counts = {}
    for row in states:
        meta = tuple(row[k] for k in fields)
        prior = old[meta]
        info = {k: prior[k] for k in ('eligible_orders', 'eligible_comparisons', 'status')}
        tables['groups'].append(dict(**row, **info))
        if meta[:2] == ('pairs','all'):
            counts[meta[3],meta[4],row['state']] = row
    require(len(counts)==16, 'selection count')
    for item in orders:
        family = item['family']
        require(family in FAMILIES, 'missing order family')
        for horizontal in ('hidden','known'):
            if horizontal == 'known' and not item['known_x']:
                continue
            for mode in ('position','combined'):
                if mode == 'combined' and item['circulation_link'] is None:
                    continue
                info = {k:item[k] for k in ('number','geometry','case','width_mm','alert','accurate',
                                            'order','circulation_link','products','family')}
                tables['membership'].append(dict(**info, horizontal=horizontal, measurement=mode))
    for (mode,horizontal,key), row in counts.items():
        selected = [r for r in tables['membership'] if r['horizontal']==horizontal
                    and r['measurement']==mode and key in (r['family'],'both')]
        require(len(selected)==row['comparisons']==row['orders'], 'order membership')
    return counts


def possible_offsets(tables, d, mode, amount, result, field, n):
    for family, options in result.items():
        for reading, pair in sorted(options.items()):
            saved = dict(row=n, family=family, observation=reading)
            if mode!='separate':
                require(pair[0].shift==pair[1].shift, 'inconsistent common origin')
            for side, cell, pos in zip('ab', family, pair, strict=True):
                shift, phase, target = pos.shift, pos.phase, pos.target
                require(shift==amount if mode=='fixed' else min(shift,d-shift)<=amount, 'offset')
                require(Axis.at(d,phase)==PATTERNS[cell], 'outline cell')
                require(Axis.at(d,pos.at_reference(d))==PATTERNS[target], 'reference cell')
                require(value(target,field)==reading, 'reference observation')
                saved['phase_'+side], saved['shift_'+side] = phase, shift
                saved['ref_'+side], saved['cell_'+side] = pos.at_reference(d), target
            tables['witnesses'].append(saved)


def summarize(tables, counts, idx, d, mode, lo, hi, amount):
    base = dict(region=idx, delta=d, mode=mode, left=edge(d,lo), right=edge(d,hi),
                lower=lo, upper=hi, singleton=int(lo==hi), sample=amount)
    if mode=='fixed' and FINE < d < 1:
        options = reach(d,amount)
        cells = {j:''.join(sorted(k)) for j,k in options.items()}
        tables['shifts'].append(dict(**base, **cells))
    for field in FIELDS:
        result = solve(d,field,mode,amount)
        label = state(result)
        require(label == ('both' if FINE<d<1 else 'none') or field!='none', 'R414 full control')
        if FINE < d < 1 and (lo!=hi or (mode!='fixed' and amount)):
            require(label=='both', 'unexpected open region separation')
        if lo != hi:
            for x in ((3*lo+hi)/4, (lo+3*hi)/4):
                other = solve(d,field,mode,x)
                require(all(result[f].keys()==other[f].keys() for f in FAMILIES), 'open interval')
        num = len(tables['results'])+1
        summary = dict(row=num, **base, field=field, state=label,
                       AB=vector(sorted(result['AB'])), AC=vector(sorted(result['AC'])))
        for key, expression in (('hidden', ('position','hidden')), ('known', ('position','known')),
                                ('signed',('combined','hidden'))):
            active = counts[*expression,label]
            summary[key] = active['comparisons']
            summary[key+'_disjoint'] = active['disjoint']
        require(counts['combined','known',label]['comparisons']==summary['signed'], 'Narrow x')
        tables['results'].append(summary)
        possible_offsets(tables,d,mode,amount,result,field,num)


def narrow(tables):
    d, tiny = F(4,5), F(1,1000)
    for mode in MODES:
        offsets = (0,tiny,F(1,5),d/2-tiny,d/2,d/2+tiny,F(3,5),d-tiny) if mode=='fixed' else (
            0,tiny,F(1,5),F(1,5)+tiny,d/2)
        for amount in offsets:
            result = solve(d,'gaps',mode,amount)
            cases = result['AB']
            for reading in ('1+1','1+2','2+1'):
                row = dict(delta=d, mode=mode, amount=amount, observation=reading,
                           conflict=int(reading in cases))
                positions = cases.get(reading,(None,None))
                for side, start, p in zip('ab',(15,0),positions,strict=True):
                    row['phase_'+side] = p.phase if p else None
                    row['shift_'+side] = p.shift if p else None
                    row['ref_'+side] = p.at_reference(d) if p else None
                    if p:
                        g = Grid(Axis.at(d,0),Axis.at(d,p.phase))
                        require(g.movement(start,23)==(0,2,0,-1), 'Narrow movement')
                tables['narrow'].append(row)


def build(orders, states, summaries):
    tables = defaultdict(list)
    counts = inventory(tables,orders,states,summaries)
    for idx,d in REGIONS:
        if FINE < d < 1:
            w = 1-d
            require(changes(d)==sorted({0,w,2*w,d-w,d-2*w}), 'shift changes')
        for mode in MODES:
            for lo,hi,x in intervals(d) if mode=='fixed' else bounds(d):
                summarize(tables,counts,idx,d,mode,lo,hi,x)
    narrow(tables)
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'),data)
        print(name,len(data))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
