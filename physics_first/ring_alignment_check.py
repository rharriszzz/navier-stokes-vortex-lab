"""R414. First admissible uncertainty and exact report arcs for a fixed image grid."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_alignment import (FAMILIES, FINE, HORIZONTAL, STATES, circular, distance, onset,
                             radii, reports, state, thresholds, witness)
from .ring_alignment_inputs import comparison, groups, recover
from .ring_components import Grid, choices
from .ring_frontier_check import records
from .ring_hidden import PATTERNS
from .ring_hidden_check import certificate
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_vertical_check import counts

SPACINGS = (F(1,2), FINE, F(7,10), F(3,4), F(4,5), F(9,10), F(1))


def common_x(row):
    return 'AA' in row['x_pairs'].split()


def inventory(tables, entries, full):
    for e in entries:
        if e.number not in full:
            continue
        r = full[e.number]
        pair = comparison(e)
        tables['orders'].append(dict(**records(e), products=vector(e.products),
            start_a=pair.i, end_a=pair.j, start_b=pair.k, end_b=pair.l,
            family=r['z_pairs'], x_pairs=r['x_pairs'], known_x=int(common_x(r)), scenarios=r['scenarios']))


def scopes(tables, entries, full, earlier):
    baseline = {(r['problem'], r['case'], r['width_mm'], r['measurement']): r for r in earlier}
    for p, site, mode, group in groups(entries):
        available = [e for e in group if mode == 'position' or e.link is not None]
        broad = [e for e in available if e.number in full]
        old = baseline[p,*site,mode]
        require(len(available)==old['eligible_orders'] and old['shared_z']==0, 'earlier inventory')
        for x in HORIZONTAL:
            meta = dict(problem=p, case=site[0], width_mm=site[1], measurement=mode, horizontal=x)
            pool = [e for e in broad if x=='hidden' or common_x(full[e.number])]
            require(len(pool) == old['orders' if x=='hidden' else 'shared_x'], 'R413 hidden comparison')
            families = sorted({full[e.number]['z_pairs'] for e in pool})
            for label, active in STATES.items():
                found = [e for e in pool if full[e.number]['z_pairs'] in active]
                tables['states'].append(dict(**meta, state=label, **counts(found), **certificate(found),
                    maps=len({e.site for e in found}), example_order=min((e.number for e in found),default=None)))
            zero = onset(F(4,5), F(0), families)
            require((not pool and zero is None) or (pool and zero.bound==F(1,5)), 'zero report')
            tables['summary'].append(dict(**meta, **counts(available,'eligible_'), **counts(pool,'full_'),
                status='no link' if not available else ('match' if pool else 'separated'),
                families=vector(families), uniform_limit=(FINE if pool else 1) if available else None,
                uniform_inf=0 if pool else None, uniform_attained=0 if pool else None,
                zero_slope=F(3,2) if pool else None, zero_constant=-1 if pool else None,
                zero_attained=int(zero.included) if pool else None))


def levels(d):
    """Reports at the seam, grid boundaries and the intervening midpoints."""
    h = d/2
    if not FINE < d < 1:
        return {'zero': F(0), 'half': h}
    t = 3*h-1
    return dict(zero=F(0), right=t, half=h, left=d-t,
                inner_right=t/2, center_c=(t+h)/2, center_b=d-(t+h)/2, inner_left=d-t/2)


def radii_to_check(d):
    h = d/2
    keep = {F(0), d/16, d/4, h}
    if FINE < d < 1:
        t, w = 3*h-1, 1-d
        keep.update((t, w, w/2, min(2*t,w)))
    return sorted(keep)


def onset_fields(value, stem):
    return {stem+'_inf': value.bound if value else None,
            stem+'_attained': int(value.included) if value else None}


def check_event(d,q,e):
    status = state(d,q,e)
    if not FINE < d < 1:
        require(status=='none', 'outside interval')
        return status, {}
    phases = {key: witness(d,q,e,key) for key in PATTERNS}
    for key, z in phases.items():
        require((z is not None) == distance(d,q,key).admits(e), 'arc distance mismatch')
        if z is not None:
            require(circular(d,q,z) <= e and choices(d,z)==[PATTERNS[key]], 'invalid marked witness')
    expect = tuple(s for s in FAMILIES if all(phases[k] is not None for k in s))
    require(STATES[status]==expect, 'phase support')
    return status, {'phase_'+key: value for key,value in phases.items()}


def contact(tables, d):
    for point,q in levels(d).items():
        meta = dict(delta=d, point=point, report=q)
        cuts = thresholds(d,q)
        info = {}
        for key in PATTERNS:
            info.update(onset_fields(distance(d,q,key) if cuts else None, key))
        for key in FAMILIES:
            info.update(onset_fields(cuts.get(key), key))
        tables['thresholds'].append(dict(**meta, **info, **onset_fields(onset(d,q),'first')))
        require(state(d,q,F(0))=='none' and state(d,q,d/2)==('both' if cuts else 'none'),
                'R413 endpoint controls')
        for lo,hi,single,label in radii(d,q):
            e = (lo+hi)/2
            actual,phases = check_event(d,q,e)
            require(actual==label, 'uncertainty interval')
            row = dict(**meta, lower=lo, upper=hi, singleton=int(single), state=label, epsilon=e)
            for key in PATTERNS:
                row['phase_'+key] = phases.get('phase_'+key)
            tables['radii'].append(row)


def bands(tables,d):
    for e in radii_to_check(d):
        length = F(0)
        for lo,hi,label in reports(d,e):
            q = (lo+hi)/2
            for probe in ((3*lo+hi)/4, q, (lo+3*hi)/4, hi%d):
                actual, _ = check_event(d,probe,e)
                require(actual==label, 'report interval')
            length += hi-lo
            tables['reports'].append(dict(delta=d, epsilon=e, lower=lo, upper=hi,
                state=label, sample_q=q, includes_zero=int(hi==d)))
        require(length==d, 'uncovered report')


def narrow(tables):
    d = F(4,5)
    eps = F(1,1000)
    for q, e in product((F(0), F(1,5), F(2,5), F(3,5)), (F(0), eps, F(1,20), F(1,5)-eps,
                                                            F(1,5), F(1,5)+eps, F(2,5))):
        label, info = check_event(d,q,e)
        a, b = info['phase_A'], info['phase_B']
        hit = 'AB' in STATES[label]
        shown = ''
        if hit:
            g,h = (Grid(PATTERNS['A'],choices(d,z)[0]) for z in (a,b))
            steps = g.movement(15,23)
            require(steps==h.movement(0,23)==(0,2,0,-1), 'Narrow conflict')
            shown = vector(steps)
        tables['narrow'].append(dict(delta=d, report=q, epsilon=e, state=label, conflict=int(hit),
            z_a=a if hit else None, z_b=b if hit else None, steps=shown))


def build(entries, full, earlier):
    tables = defaultdict(list)
    inventory(tables,entries,full)
    scopes(tables,entries,full,earlier)
    for d in SPACINGS:
        contact(tables,d)
        bands(tables,d)
    narrow(tables)
    require({k: len(v) for k,v in tables.items()} == dict(orders=56, states=352, summary=88,
            thresholds=38, radii=194, reports=144, narrow=28), "R414 table inventory")
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, data in tables.items():
        write_csv(folder/(name+'.csv'),data)
        print(name,len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
