"""R388. Compare the saved readings without a known slowing or calibration."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .ring_agreement import PATHS, STATES, Reading, compare, examples, interval
from .ring_direction import down
from .ring_direction_forward import AGREE, METHODS
from .ring_far import ORIGINS
from .ring_gain_forward import discrepancy
from .ring_grid_check import verify_manifest
from .ring_loop import RESOLVED
from .ring_mixed import upper
from .ring_opposite import MODELS
from .ring_outline_geometry import OFFSETS, labels
from .ring_outline_measure import PRIMARY
from .ring_radius import require
from .ring_radius_check import read
from .ring_retrace import ASSIGNMENTS, COMPARISONS, EDGES, Difference, outcomes, select
from .ring_shear_inputs import saved
from .ring_sides import SIDES
from .ring_thresholds import write_csv


def index(rows, keys):
    names = keys.split()
    data = {tuple(r[k] for k in names): r for r in rows}
    require(len(data) == len(rows), 'duplicate key')
    return data


def observations(site, tables):
    """Uncalibrated readings from only the R383 outward integrals and costs."""
    data = {}
    for side in SIDES:
        for i, off in enumerate(OFFSETS):
            meta = dict(**site, side=side, **labels(off))
            charge = F(float(saved('r383/uncertainty', **meta)['endpoint']))
            paths = {}
            for o, p in product(ORIGINS, METHODS):
                row = saved('r383/integrals', **meta, origin=o, method=p)
                paths[o, p] = F(row['x'])+F(row['z'])
                discrepancy(paths[o, p], float(row['net']), AGREE)
            data[side, i] = paths, charge
    readings = []
    for i, (a, b) in enumerate(ASSIGNMENTS):
        (f, ef), (g, eg) = data['facing', a], data['far', b]
        u = Reading(g[PRIMARY]-f[PRIMARY], ef+eg)
        error = max(abs(g[k]-f[k]-u.value) for k in f)
        require(ef > 0 and eg > 0 and error < u.radius, 'projection or charge')
        l, h = interval(u.value)
        tables['readings'].append(dict(**site, index=i, facing=f[PRIMARY], far=g[PRIMARY],
            value=u.value, facing_cost=float(ef), far_cost=float(eg), radius=u.radius,
            strict_low=down(u.value-4*u.radius), path_error=upper(error), lower=l, upper=h))
        readings.append(u)
    return readings


def sections(site):
    maps = {}
    for side, kind in product(SIDES, ('net', 'loop')):
        edges = maps[side, kind] = {}
        for a, b in EDGES:
            r = saved('r387/sections', **site, side=side, first=a, second=b, quantity=kind)
            d = Difference(F(r['delta']), F(r['common']), float(r['paired']), float(r['separate']))
            require(all(d.direction(m) == r[m+'_sign'] for m in MODELS), 'lost section signs')
            edges[a, b] = d
    return maps


def trial(i, j, model, readings, maps):
    (a, b), (c, d) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    f = select(maps['facing', 'net'], a, c)
    g = select(maps['far', 'net'], b, d)
    delta = g.value-f.value
    charge = F(f.cost(model))+F(g.cost(model))
    require(charge > 0 and abs(g.common-f.common-delta) <= charge, 'common path')
    result = compare(readings[i], readings[j], delta, charge)
    return dict(first=i, second=j, model=model, facing_cost=f.cost(model), far_cost=g.cost(model),
                **result)


def annotate(row, maps, old, previous):
    """Join the historical verdicts and warning counts *after* the decision."""
    i, j, model = row['first'], row['second'], row['model']
    key = row['case'], row['width_mm']
    earlier = old[*key, str(i), str(j), model]
    decisions = [previous[*key, str(k), model]['decision'] for k in (i, j)]
    group = outcomes(*decisions)
    require(group == earlier['outcomes'] and
            decisions == [earlier['decision_'+k] for k in ('first', 'second')], 'earlier verdict')
    require(group != 'pass_pass' or row['decision'] != 'incompatible', 'two passes ruled out')
    signs = []
    for side, a, b in zip(SIDES, ASSIGNMENTS[i], ASSIGNMENTS[j], strict=True):
        sign = select(maps[side, 'loop'], a, b).direction(model, a == b)
        require(sign == earlier[side+'_sign'], 'changed loop difference')
        signs.append(sign)
    resolved = sum(k in RESOLVED for k in signs)
    require(resolved == int(earlier['resolved']), 'changed loop count')
    return dict(outcomes=group, two_points=earlier['two_points'], resolved=resolved,
                fixed=signs.count('fixed'))


def summary(rows):
    for model, decision, status in product(MODELS, STATES, PATHS):
        group = [r for r in rows if (r['model'], r['decision'], r['two_points'])
                 == (model, decision, status)]
        signals = Counter(r['resolved'] for r in group)
        pairs = Counter(r['outcomes'] for r in group)
        quiet = [r for r in group if not r['resolved']]
        yield dict(model=model, decision=decision, two_points=status, total=len(group),
            neither=signals[0], one=signals[1], both=signals[2],
            both_pass=pairs['pass_pass'], pass_fail=pairs['pass_fail'], both_fail=pairs['fail_fail'],
            open_verdict=sum(v for k, v in pairs.items() if 'unresolved' in k),
            both_changed_neither=sum(r['fixed'] == 0 for r in quiet),
            maps=len({(r['case'], r['width_mm']) for r in group}),
            maps_neither=len({(r['case'], r['width_mm']) for r in quiet}))


def run(folder: Path):
    folder.mkdir()
    verify_manifest('r388', 351)
    tables = defaultdict(list)
    tables['examples'] = list(examples())
    old = index(read('r387/comparisons.csv'), 'case width_mm first second model')
    previous = index(read('r387/assignments.csv'), 'case width_mm index model')
    sites = list(dict.fromkeys(k[:2] for k in old))
    require((len(old), len(previous), len(sites)) == (6000, 500, 10), 'observations')
    for case, width in sites:
        meta = dict(case=case, width_mm=width)
        readings = observations(meta, tables)
        maps = sections(meta)
        for i, j in COMPARISONS:
            decisions = set()
            for m in MODELS:
                row = dict(**meta, **trial(i, j, m, readings, maps))
                row.update(annotate(row, maps, old, previous))
                tables['comparisons'].append(row)
                decisions.add(row['decision'])
            require(decisions != {'compatible', 'incompatible'}, 'conflicting allowances')
        print('Compared', case, width, flush=True)
    tables['summary'] = list(summary(tables['comparisons']))
    require({k: len(v) for k, v in tables.items()} ==
            dict(examples=36, readings=250, comparisons=6000, summary=18), 'inventory')
    for k, rows in tables.items():
        write_csv(folder/(k+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
