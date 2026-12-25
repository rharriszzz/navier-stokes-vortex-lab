"""Keep the two resolved gap controls and test circulation scaling in flux units."""
from fractions import Fraction as F

from . import ring_gap_point_readings as point, ring_grid_check as grid
from . import ring_mean_transfer as previous, ring_true_width_check as rates
from .ring_calibration import Interval
from .ring_fixed_endpoint import one, rows, verify
from .ring_gap_point import strict_test, width_limits
from .ring_gap_width import FULL
from .ring_map_check import saved_interval
from .ring_mixed import FLOOR, H, upper
from .ring_offsets_check import fixed
from .ring_radius import require
from .ring_radius_check import read
from .ring_sides import SIDES
from .ring_transfer_check import agreement


def small_gap(refs):
    """R374 recorded exact conditions on the two affine margins, including validation."""
    label = 'gap_low'
    start = read('r372/bounds.csv')
    for r in start:
        verify(r, base=saved_interval(refs.exact[label], 'pct'))
    slopes = [(saved_interval(r, 'lower'), saved_interval(r, 'upper'))
              for r in read('r374/slopes.csv')]
    extra = []
    for q in range(3):
        costs = rows('r373/validation', label, index=q)
        require(tuple(r['side'] for r in costs) == SIDES
                and costs[0]['additional_pct'] == costs[1]['additional_pct'], 'R373 validation')
        extra.append(Interval.around(0., float(costs[0]['additional_pct'])))
    tables = dict(margins=[])
    rates.margins(label, start, slopes, tables, extra)
    point.same_rows(tables['margins'], read('r374/margins.csv'), 'R374 margins')
    tests = rates.conditions(tables['margins'], F(H))
    point.same_rows([dict(release=label, assumed_min_mm=H, **r) for r in tests],
                    rows('r374/conditions', label, assumed_min_mm=H), 'R374 conditions')
    result = rates.assess(tests, F(0))
    old = one('r374/summary', label, assumed_min_mm=H)
    require(result['decision'] == old['all_widths'] == 'sufficient'
            and result['slack'] == float(old['slack_all'])
            and result['largest'] == float(old['largest_all']), 'R374 full correction')
    def margin(side):
        return min(r['margin_low']+min(F(0), r['rate_low'])
                   for r in tests if r['side'] == side)
    lo, hi = -upper(1-margin('lower')), upper(1-margin('upper'))
    require(max(-lo, hi) == result['largest'], 'R374 signed limits')
    direct = [one('r367/comparison', label, readings='direct', assumed_mm=H)]
    direct.extend(rows('r368/comparison', label, readings='direct', assumed_mm=H))
    require(len(direct) == 3 and all(float(r.get('true_mm', r.get('width_mm'))) == H
            for r in direct), 'three earlier direct sites')
    require(one('r367/comparison', label, readings='direct', assumed_mm=0.)['decision'] == 'fail'
            and one('r367/comparison', label, readings='direct', assumed_mm=.375)['decision']
            == 'unresolved', 'earlier controls')
    return lo, hi, result['slack'], direct


def large_gap(refs):
    """R376 uses the point lower and full upper after proving the polynomial sign."""
    label = 'gap_high'
    other, _, rule, _ = point.inputs()
    require(other.factor == refs.factor, 'R376 calibration')
    start = one('r376/bounds', label)
    verify(start, factor=refs.factor, effect=saved_interval(refs.exact[label], 'effect'))
    values = tuple(saved_interval(start, k) for k in ('lower', 'upper'))
    lo, hi = width_limits(values, rule.limits(1.), (rule.d, rule.e))
    checks = [strict_test('all', 'lower', lo), strict_test('all', 'upper', hi)]
    point.same_rows(checks, rows('r376/conditions', label, scope='all'), 'R376 conditions')
    old = one('r376/summary', label, scope='all')
    verify(old, lower=lo, upper=hi, d=rule.d, e=rule.e)
    slack = min(r['slack'] for r in checks)
    require(float(old['slack']) == slack > 0 and old['enclosure'] == 'sufficient'
            and one('r376/summary', label, scope='previous')['enclosure'] == 'inconclusive',
            'R376 limits')
    observations = rows('r375/direct_observations', label)
    require(len(observations) == 10, 'R375 inventory')
    return lo.low, hi.high, slack, observations


def scaling(refs, tables):
    """Repeat the R366 checks, then test the unnormalized rate on every common index."""
    shared = dict(joint=dict(rims=read('r366/joint_rims.csv')),
                  axis=dict(ranges=read('r366/axis_ranges.csv')),
                  samples=tables['matched'], scaling=[])
    strengths = ('gamma_low', 'gamma_high')
    for label in strengths:
        previous.scale_check(label, refs, shared)
    point.same_rows(shared['scaling'], read('r366/scaling.csv'), 'R366 scaling')
    records = [dict(source='r366', reference='nominal', **r) for r in shared['scaling']]

    def check(label, reference, name, measured, ref, source):
        ratio = refs.cases[label].gamma/refs.cases[reference].gamma
        predicted = fixed(ratio)*ref
        delta = agreement(measured, predicted, 10*FLOOR, 'circulation scaling '+name)
        records.append(dict(source=source, reference=reference, release=label,
            quantity=name, scale=ratio, **grid.columns(measured=measured, nominal=ref,
            predicted=predicted, discrepancy=delta)))

    errors = {(r['release'], r['side']): float(r['total'])
              for r in tables['uncertainty'] if r['origin'] == 'peak'}
    controls = {(r['release'], r['side'], r['origin'], r['true_index']): r
                for r in tables['controls']}
    for (label, side, origin, index), r in controls.items():
        if label not in strengths:
            continue
        require(int(r['index']) == FULL, 'wrong scaling control')
        for term in ('center', 'lower', 'upper'):
            def value(name):
                x = controls[name, side, origin, index]
                return Interval.around(float(x[term]), errors[name, side])
            check(label, 'nominal', f'{side}_{origin}_{index}_{term}',
                  value(label), value('nominal'), 'derivative')

    # Only the two changed strengths share all five direct grids. Compare
    # those to each other, without manufacturing new nominal placements.
    def observations(label):
        return {(r['width_mm'], r['phase_x'], r['phase_z']): r for r in tables['observations']
                if r['release'] == label}
    low, high = map(observations, strengths)
    require(low.keys() == high.keys() and len(low) == 5, 'common direct sites')
    for key in low:
        for side in SIDES:
            check('gamma_high', 'gamma_low', '_'.join((side, *key)),
                  saved_interval(high[key], side), saved_interval(low[key], side), 'direct')
    require(len(records) == 156+2*2*2*32*3+10, 'scaling inventory')
    return [{k.replace('nominal', 'reference_value'): v for k, v in r.items()} for r in records]
