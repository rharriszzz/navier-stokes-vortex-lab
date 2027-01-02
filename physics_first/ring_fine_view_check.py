"""R440. Rebuild the second-view comparison from the fixed 9 mm measurement."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

import numpy as np

from .ring_far import ORIGINS
from .ring_fine_geometry import addresses, bulk, centers, integrate, proposals, switches
from .ring_fine_interval import BASE, enclose
from .ring_fine_rules import A, BUDGET, SLOPES, TESTS, Sample, Scale, decision, envelope
from .ring_fine_wave import examples
from .ring_grid import TAU
from .ring_grid_check import MID, verify_manifest
from .ring_map_check import SETTINGS
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read
from .ring_square_flux import FLOOR, IMPROVED, down, up
from .ring_square_interval import CHORDS
from .ring_square_reading import recover
from .ring_thresholds import write_csv

PLAN = '2fb054af8fa4441bb89b07c40670e1a9091face810677c8aa1fbb60a19cebd37'
INPUTS = '89339965900f8bf14a5e5624e4bc31ad04dbeb5af3a9ea1b8a6f7037a9304fce'
PRIOR = dict(length='length', coarse='envelope', wide='wave')


def reopen():
    for file, digest in [('PLAN.md', PLAN), ('inputs.sha256', INPUTS)]:
        require(sha256((EVIDENCE/'r440'/file).read_bytes()).hexdigest() == digest, file)
    verify_manifest('r440', 1702)
    previous = defaultdict(list)
    scale, limits, rims, grids = recover(previous)
    require(A == IMPROVED and set(previous) == {'geometry', 'recovery', 'reference'}, 'R439')
    for name, records in previous.items():
        require([{k: str(v) for k, v in r.items()} for r in records] == read(f'r439/{name}.csv'),
                'changed original '+name)
    return scale, limits, rims, grids


def ordered_walk(other, axes, levels, nodes, primary, alternate, arcs):
    edges, roots, indices = primary
    alt_edges, alt_roots, alt_indices = alternate
    require(len(alt_edges) == len(edges) and np.array_equal(indices, alt_indices), 'root order')
    change = within(alt_edges-edges, 1e-7, 'spline cell cuts')
    shift = within(alt_roots-roots, 1e-7, 'spline switch angles')
    cuts = np.sort(np.r_[0., alt_edges, alt_roots, TAU])
    require(len(arcs) == len(cuts)-1, 'missing arcs')
    p = other.path((cuts[1:]+cuts[:-1])/2)[0]
    parent, child = centers(axes, p, nodes)
    # Check both independently retrieved squares and the full branch order.
    for actual, prefix in ((parent, ''), (child, 'fine_')):
        expected = [[float(r[prefix+j]) for j in 'xz'] for r in arcs]
        require(np.array_equal(actual, expected), 'spline center sequence')
    u = np.hypot(np.linalg.norm(p-parent, axis=1), np.sqrt(1/24))
    v = np.hypot(np.linalg.norm(p-child, axis=1), np.sqrt(1/96))
    active = np.searchsorted(np.asarray(levels, dtype=float), u-v)
    require(np.array_equal(active, [r['active'] for r in arcs]), 'spline branch sequence')
    return change, shift


def controls(rim, origin, grid, nodes, levels, tables):
    fine, other = rim.curves[origin, 'fine'], rim.alternate[origin]
    peak = rim.curves['peak', 'fine'].center
    axes = grid.axes
    cuts = switches(fine, axes, levels)
    alt = switches(other, axes, levels, nodes)
    b, proofs, arcs = enclose(fine, peak, axes, levels, cuts)
    edge_delta, root_delta = ordered_walk(other, axes, levels, nodes, cuts, alt, arcs)
    meta = dict(side=rim.side, origin=origin)
    for j, r in enumerate(arcs):
        tables['arcs'].append(dict(**meta, index=j, **r))
    for j, (axis, (lo, hi)) in enumerate(zip(axes, b['ranges'], strict=True)):
        tables['support'].append(dict(**meta, axis='xz'[j], first=axis[0], last=axis[-1],
            parents=len(axis), children=2*len(axis), chords=CHORDS, second=up(b['p'][2]),
            low=down(lo), high=up(hi), edges=sum(r['exit'] == 'xz'[j] for r in arcs)))
    for key, fourth, maximum in zip(BASE, b['fourth'], b['maximum'], strict=True):
        tables['derivatives'].append(dict(**meta, quantity=key, fourth=up(fourth),
            maximum=up(maximum), gain_second=up(2*b['p'][2]+15*b['p'][1]**2),
            radius_tail=up(b['tail'], 10**18), derivative_tail=up(b['tail_derivative'], 10**18)))

    values = {}
    for name in SETTINGS:
        curve = rim.curves[origin, name]
        split = cuts if name == 'fine' else switches(curve, axes, levels)
        values[name] = integrate(curve, axes, peak, levels, 12, split)
    for order in (4, 8):
        values[f'gauss_{order}'] = integrate(fine, axes, peak, levels, order, cuts)
    labeled = switches(fine, axes, levels, relabel=True)
    values['relabel'] = integrate(fine, axes, peak, levels, 12, labeled, relabel=True)
    values['spline'] = integrate(other, axes, peak, levels, 12, alt, nodes)
    area = bulk(other, peak)
    for key, flux in area.items():
        within(flux-values['spline'][key], 1e-9, key+' bulk')
    for setting, r in values.items():
        tables['refinements'].append(dict(**meta, setting=setting, **r))
        if setting in ('fine', 'spline', 'relabel'):
            within(r['area']-float(rim.levels[origin]['area_mm2']), 1e-8, 'original outline')
            for key in area:
                within(r[key+'_tangent'], 1e-9, key+' circulation')
            require(r['edges'] == len(cuts[0]) and r['switches'] == len(cuts[1]),
                    'representation change')
        require(r['h0'] == r['fine'] and r['active0'] == r['length']
                and r[f'h{len(levels)-1}'] == r['coarse']
                and r[f'active{len(levels)-1}'] == 0, 'wrong limits')
    results = {}
    for key, proof in proofs.items():
        v = F(values['fine'][key])
        lo, hi = proof['low'], proof['high']
        require(lo <= v <= hi and hi-lo < F(2, 10**6), 'unconfirmed '+key)
        tables['enclosures'].append(dict(**meta, quantity=key, center=float(v), **proof,
            edge_shift=edge_delta, switch_shift=root_delta, edges=len(cuts[0]),
            switches=len(cuts[1]), panels=sum(r['panels'] for r in arcs), bulk=area.get(key, '')))
        delta = {k: abs(F(d[key])-v) for k, d in values.items()}
        costs = {k: up(delta[f'{k}_{mid}']) for k, mid in MID.items()}
        costs.update(independent=up(delta['spline']), relabel=up(delta['relabel']),
                     area_check=up(abs(v-F(area[key]))) if key in area else F(0),
                     integral=up(max(v-lo, hi-v)))
        require(max(costs.values()) < FLOOR, 'unresolved last change in '+key)
        total = sum(costs.values(), FLOOR)
        tables['costs'].append(dict(**meta, quantity=key, floor=FLOOR, **costs, subtotal=total))
        results[key] = v, total, lo, hi
    return results


def side_checks(rim, grid, nodes, levels, tables):
    data = {o: controls(rim, o, grid, nodes, levels, tables) for o in ORIGINS}
    prior = {r['quantity']: r for r in read('r439/sides.csv') if r['side'] == rim.side}
    combined = {}
    for key, (v, cost, lo, hi) in data['peak'].items():
        line, other, low, high = data['line'][key]
        shift = up(abs(v-line))
        require(shift < FLOOR, 'origin change '+key)
        lo, hi = min(lo, low), max(hi, high)
        old = F(0)
        if key in PRIOR:
            r = prior[PRIOR[key]]
            for value, column in ((v, 'peak'), (line, 'line')):
                within(float(value)-float(r[column]), 1e-12, 'old '+column+' '+key)
                require(F(r['low']) <= value <= F(r['high']), 'previous enclosure')
            old = F(r['sensitivity'])+up(abs(v-F(float(r['peak']))))
        error = max(shift+max(cost, other), old)
        if key.startswith('h') or key in ('coarse', 'fine'):
            require(error <= BUDGET, 'fixed allowance exceeded')
        tables['sides'].append(dict(side=rim.side, quantity=key, peak=float(v), line=float(line),
            shift=shift, retained=old, sensitivity=error, low=lo, high=hi))
        combined[key] = v, error, lo, hi
    print(rim.side, 'checked both origins, bounds and waves.', flush=True)
    return combined


def assemble(levels, sides, tables):
    nodes = []
    for i, t in enumerate(levels):
        v, cost, lo, hi = (x+y for x, y in zip(*(r[f'h{i}'] for r in sides), strict=True))
        length, _, low, high = (x+y for x, y in zip(*(r[f'active{i}'] for r in sides),
                                                     strict=True))
        require(0 < lo <= v <= hi and 0 <= low <= length <= high and cost <= 2*BUDGET,
                'combined bounds')
        nodes.append(Sample(t, lo, hi, low, high))
        tables['nodes'].append(dict(index=i, t=t, center=v, low=lo, high=hi,
            active=length, active_low=low, active_high=high, sensitivity=cost, budget=2*BUDGET))
    require(nodes[-1].active_high == 0 and all(p.low < q.low and p.high < q.high
            and p.active_low > q.active_high for p, q in zip(nodes, nodes[1:])),
            'saturation or monotonicity')
    for p, row in zip(nodes, tables['nodes'], strict=True):
        # A nearby tangent can improve the outward-rounded endpoint at p.
        low, high = envelope(nodes, p.t)
        require(low == p.low and low <= row['center'] <= high <= p.high, 'inconsistent tangent')
        row['tangent_high'] = high
    return nodes


def brackets_checked(nodes, brackets, scale, limits, tables):
    """Bracket every crossing, including each guarded inequality separately."""
    for slope in SLOPES:
        for side, m in limits.items():
            for test, room in zip(TESTS, m.tests, strict=True):
                for guarded in (True, False):
                    if not guarded and room != min(m.tests):
                        continue
                    target = scale.target(room, slope, guarded)
                    if target < nodes[0].low or target > nodes[-1].high:
                        continue
                    r, = (r for r in brackets if (r['slope'], r['side'], r['test'], r['guarded'])
                          == (slope, side, test, guarded))
                    p, q = (next(n for n in nodes if n.t == r[k]) for k in ('left', 'right'))
                    require(p.high < target < q.low and q.active_low > 0, 'unverified contact')
                    # A positive active length through q makes the crossing unique.
                    # Tighten inward with the right-going tangent and the lower chord.
                    inside = p.t+(target-p.high)/p.active_high
                    outside = p.t+(target-p.low)*(q.t-p.t)/(q.low-p.low)
                    lo = down(inside*slope*A, 10**15)-F(1, 10**15)
                    hi = up(outside*slope*A, 10**15)+F(1, 10**15)
                    require(p.t*slope*A < lo < hi < q.t*slope*A and (q.t-p.t)*slope*A <= F(1, 10**9)
                            and envelope(nodes, lo/(slope*A))[1] < target
                            and envelope(nodes, hi/(slope*A))[0] > target, 'contact bracket')
                    tables['cutoffs'].append(dict(**r, eta_left=p.t*slope*A, eta_right=q.t*slope*A,
                        left_high=p.high, right_low=q.low, eta_safe=lo, eta_insufficient=hi))
                    print(side, test, 'guarded' if guarded else 'central', float(lo), float(hi))
    require(len(brackets) == len(tables['cutoffs']), 'unmatched crossing')


def comparisons(scale, limits, nodes, tables):
    old = [r for r in read('r439/decisions.csv') if r['kind'] == 'mean']
    require(len(old) == 2 and old[0]['strict_rate'] == old[1]['strict_rate'], 'old rates')
    rate, bound = F(old[0]['strict_rate']), F(old[0]['coeff_high'])
    for slope in SLOPES:
        for p in [None, *nodes]:
            if p is None:
                t = eta = 'none'
                flow = slope*bound
                central = slope*F(old[0]['gain'])
                lower = upper = rate*slope
            else:
                t, eta = p.t, p.t*slope*A
                lo, hi = envelope(nodes, t)
                flow = slope*min(bound, A*hi)
                central = scale.s*slope*A*next(r['center'] for r in tables['nodes'] if r['t'] == t)
                lower, upper = (min(slope*rate, scale.charge(h, slope)) for h in (lo, hi))
            require(0 < lower <= upper and upper >= scale.maximum*flow and upper >= central,
                    'uncovered scale endpoint')
            row = dict(slope=slope, t=t, eta=eta, abs_J_high=flow,
                       central=central, guarded_low=lower, guarded_high=upper)
            for side, m in limits.items():
                for test, room in zip(TESTS, m.tests, strict=True):
                    row[side+'_'+test] = room-upper
                row[side] = decision(lower, upper, min(m.tests))
            tables['comparison'].append(row)


def run(folder: Path):
    s, limits, rims, grids = reopen()
    print('Recovered two signed outlines, both origins, 220 means and all R439 charges.', flush=True)
    scale = Scale(-F(s.value), -F(s.high), -F(s.low))
    levels, brackets = proposals(rims, grids, scale, limits)
    tables = defaultdict(list)
    nodes = addresses(grids)
    sides = [side_checks(r, g, nodes, levels, tables) for r, g in zip(rims, grids, strict=True)]
    samples = assemble(levels, sides, tables)
    brackets_checked(samples, brackets, scale, limits, tables)
    comparisons(scale, limits, samples, tables)
    examples(rims, grids, sides, s, limits, tables)
    folder.mkdir()
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
        print(name, len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
