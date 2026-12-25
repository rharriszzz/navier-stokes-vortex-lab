"""Compare the fixed full-square inverse on a single existing 8 mm release."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
import json
from pathlib import Path

from . import ring_fixed_rate as rate, ring_fixed_readings as direct, ring_grid_check as grid
from .ring_average import release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_fixed_endpoint import INDEX, LABELS, endpoint
from .ring_gap_point import cost, total
from .ring_gap_width import FULL, Transfer
from .ring_map_check import saved_interval
from .ring_mean_bound_check import probes
from .ring_mean_transfer import inputs as matched_inputs
from .ring_mixed import H, ORDER
from .ring_radius import require
from .ring_radius_check import EVIDENCE, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines


def inputs():
    grid.verify_manifest('r377', 157)
    refs = matched_inputs()[0]
    require(len(LABELS) == 7 and all(refs.cases[k].gap == .008 for k in LABELS),
            '8 mm release inventory')
    return refs


def inventory(label):
    n = 4 if label == 'nominal' else 5
    return dict(endpoint=1, endpoint_costs=8, refinements=52, controls=128, uncertainty=4,
                probes=64, integrals=16, signed=32, slopes=1, checks=32,
                matched=n, nodes=2*n, direct_budgets=44*n, direct_rims=2*n,
                direct_uncertainty=16*n, charged=2*n, observations=n, values=4*n,
                validation=2, comparison=n, conditions=4, transfer=1)


def rule_for(start, slope, extra):
    """Only the represented derivative moves. The value already carries the tail."""
    require(start['release'] == slope['release'] and start['release'] in LABELS
            and int(start['width_index']) == INDEX and int(slope['index']) == FULL
            and float(start['assumed_mm']) == H, 'wrong endpoint or derivative')
    validation = Interval.around(0., cost(float(start['rounding_pct']), extra))
    a, b = [total(saved_interval(start, k), validation) for k in ('lower', 'upper')]
    d, e = [saved_interval(slope, k) for k in ('lower', 'upper')]
    require(a.value <= b.value and d.value <= e.value, 'reversed error or rate limits')
    return Transfer(a, b, d, e)


def conditions(label, rule):
    """Evaluate both strict affine tests without rounding the endpoint margins."""
    for side, sign, bound, derivative in (('lower', 1, rule.lower, rule.e),
                                           ('upper', -1, rule.upper, rule.d)):
        for lam in (0, 1):
            def margin(a, b):
                return 1+sign*(F(a)-(1-lam)*F(b))
            m = margin(bound.value, derivative.value)
            lo, hi = sorted([margin(bound.low, derivative.high), margin(bound.high, derivative.low)])
            minus, plus = 4*lo-3*m, 5*m-4*hi
            yield dict(release=label, side=side, lam=lam, true_mm=lam*H,
                       center=m, low=lo, high=hi, minus=minus, plus=plus,
                       slack=float(min(minus, plus)), resolved=min(minus, plus) > 0)


def compare(label, rule, observations, tables):
    for r in observations:
        require(r['release'] == label and r['assumed_mm'] == H and r['lam'] == (r['width_mm']/H)**2,
                'reading identity')
        lo, hi = rule.limits(r['lam'])
        v = saved_interval(r, 'pct')
        require(lo.low <= v.low <= v.high <= hi.high, 'direct interval outside transfer')
        keys = ('release', 'case', 'phase_x', 'phase_z', 'width_mm', 'lam', 'decision')
        tables['comparison'].append(dict(**{k: r[k] for k in keys}, above=v.low-lo.low,
            below=hi.high-v.high, **grid.columns(lower=lo, upper=hi, measured=v)))
    tests = list(conditions(label, rule))
    tables['conditions'].extend(tests)
    active = min(tests, key=lambda r: min(r['minus'], r['plus']))
    decision = 'sufficient' if all(r['resolved'] for r in tests) else 'inconclusive'
    misses = sum(r['decision'] == 'fail' for r in observations)
    require(not (misses and decision == 'sufficient'), 'measured miss inside sufficient bound')
    lo, hi = rule.limits(0.)
    row = dict(release=label, assumed_mm=H, enclosure=decision, measured_misses=misses,
        controls=len(observations), gate=active['side'], gate_true_mm=active['true_mm'],
        slack=active['slack'], low_all=min(rule.lower.low, lo.low), high_all=max(rule.upper.high, hi.high),
        **grid.columns(d=rule.d, e=rule.e, point_lower=lo, point_upper=hi,
                       square_lower=rule.lower, square_upper=rule.upper))
    tables['transfer'].append(row)
    return row


def verify_geometry(label, controls):
    previous = 'r364' if label == 'nominal' else 'r366'
    old = json.loads((EVIDENCE/previous/'controls.json').read_text())
    for k in ('geometry', 'direct', 'patches'):
        saved = [r for r in old[k] if r['release'] == label]
        require(saved == json.loads(json.dumps(controls[k], allow_nan=False)), 'changed '+k)


def run(label, folder: Path):
    refs = inputs()
    tables = defaultdict(list)
    start = endpoint(refs, label, tables['endpoint_costs'])
    tables['endpoint'].append(start)
    scale = saved_interval(start, 'scale')
    cases, sites = direct.locations(label)
    controls = dict(geometry=[], direct=[], patches=[], max_relative_level=0.)
    rims = {o.side: o for o in outlines(refs, label, controls)}
    sources = {s: release_patches(o, FINE.source) for s, o in rims.items()}
    for s in SIDES:
        controls['patches'].append(probes(rims[s], sources[s]))
    verify_geometry(label, controls)
    nets = direct.compare(refs, rims, sources, cases, controls, tables)
    print(label, 'matched and fixed', len(cases), flush=True)
    sides = {}
    for s in SIDES:
        sides[s] = rate.measure(rims[s], sources[s], sites, tables)
        direct.check_values(rims[s], sources[s][FINE.source, ORDER], cases, sites, nets, tables)
        print(label, s, 'split values, rates and integrals verified', flush=True)
    slopes = rate.contrast(label, scale, sides, tables)
    rate.check_probes(label, sites, scale, sides, slopes, tables)
    extra = direct.validation(label, scale, tables)
    rule = rule_for(start, tables['slopes'][0], extra)
    row = compare(label, rule, tables['observations'], tables)
    counts = {k: len(records) for k, records in tables.items()}
    require(counts == inventory(label), 'release inventory '+str(counts))
    folder.mkdir()
    save_json(folder/'controls.json', controls)
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
    print(label, 'rate', rule.d.low, rule.e.high)
    print(label, 'error', row['low_all'], row['high_all'], 'strict slack', row['slack'],
          row['enclosure'], 'measured misses', row['measured_misses'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', choices=LABELS)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    run(args.release, args.directory)
