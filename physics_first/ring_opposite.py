"""R384. Reassign the far outline without changing the measurement or its costs."""
from collections import defaultdict
from fractions import Fraction as F

from .ring_direction import down
from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy
from .ring_mixed import H, upper
from .ring_outline import decision
from .ring_outline_geometry import OFFSETS, ZERO, labels
from .ring_radius import require
from .ring_shear_inputs import saved
from .ring_velocity_sites import response

MODELS = ('paired', 'separate')


def opposite(off: tuple) -> tuple:
    require(off in OFFSETS, 'unlisted facing displacement')
    return -off[0], -off[1]


def assignment(off: tuple) -> dict:
    """dx_um,dz_um are facing displacements. Relative means facing minus far."""
    x, z = opposite(off)
    return dict(**labels(off), far_dx_um=x, far_dz_um=z,
                relative_dx_um=off[0]-x, relative_dz_um=off[1]-z)


def divided_change(off, facing, far, weights, baseline, values):
    """Q is divided by the signed displacement on *its own* side.

    W_F(d) − W_B(−d) − [W_F(0) − W_B(0)] = t [Q_F(d) + Q_B(−d)].
    Form both vectors at each global address, including any overlap.
    """
    opposite(off)
    require(facing.keys() | far.keys() == weights.keys() == baseline.keys() == values.keys(),
            'incomplete divided vector')
    t = F(sum(off), 1000)/F(H)
    zero = (0., 0.)
    divided, change = {}, {}
    for k in values:
        a, b = facing.get(k, zero), far.get(k, zero)
        divided[k] = tuple(t*(F(x)+F(y)) for x, y in zip(a, b, strict=True))
        change[k] = tuple(x-y for x, y in zip(weights[k], baseline[k], strict=True))
    norm_error = upper(sum(abs(change[k][i]-divided[k][i]) for k in values for i in (0, 1)))
    require(norm_error < AGREE, 'divided vector identity')
    delta = response(change, values)
    product = response(divided, values)
    return dict(delta=delta, divided=product, weight_error_mm=norm_error,
                product_error=discrepancy(product, delta, AGREE))


def amplification(equal: F, other: F, equal_cost: F, other_cost: F) -> dict:
    """Compare changes in percentage points, never the final percentage errors.

    Ratios use magnitudes. Use the worst directions of both fourfold charges.
    If the denominator might vanish there is no finite upper ratio.
    """
    require(min(equal_cost, other_cost) >= 0, 'negative sensitivity')
    a, b = abs(equal), abs(other)
    low_a, high_a = max(0, a-4*equal_cost), a+4*equal_cost
    low_b, high_b = max(0, b-4*other_cost), b+4*other_cost
    return dict(ratio=float(b/a) if a else None,
                low_ratio=max(0., down(low_b/high_a)) if high_a else None,
                high_ratio=upper(high_b/low_a) if low_a else None,
                strict_advantage=down(low_b-high_a))


def clearance(conditions):
    """Return the smaller test proving a miss, or the least of all four for a pass."""
    positive = min(min(m['minus'], m['plus']) for m in conditions)
    negative = max(min(m['miss_minus'], m['miss_plus']) for m in conditions)
    require(min(positive, negative) <= 0, 'conflicting strict decisions')
    proof = max(positive, negative)
    return down(proof) if proof > 0 else None


def evaluate_assignment(row, scale, sample, sections, off, model):
    """Use the unchanged R383 rule with the far displacements reversed."""
    require(off in OFFSETS, 'unexpected assignment')
    require(model in MODELS, 'unknown section cost')
    parts = {'facing': sections['facing'],
             'far': {d: sections['far'][opposite(d)] for d in OFFSETS}}
    result = defaultdict(list)
    decision(row, scale, sample, parts, off, model, result)
    for rows in result.values():
        for record in rows:
            record.update(assignment(off))
    terms, = result['response']
    summary, = result['summary']
    change, extra = terms['delta_estimate'], F(terms['estimate_cost'])
    summary.update(delta_estimate=float(change), low_delta_estimate=down(change-extra),
                   high_delta_estimate=upper(change+extra),
                   decision_clearance=clearance(result['conditions']))
    require((summary['decision_clearance'] is None) == (summary['decision'] == 'unresolved'),
            'decision and clearance disagree')
    return result


def equal_reference(row, scale, sample, sections, off):
    """Reproduce every field and both margins, including the unresolved shifts."""
    old = defaultdict(list)
    for model in (*MODELS, 'shared'):
        state = decision(row, scale, sample, sections, off, model, old)
        if model == 'paired':
            close = sample.name == 'lower' and sample.width == 0. and off in ((-1, 0), (0, -1))
            require(state == ('unresolved' if close else 'pass'), 'changed common shift')
        if model == 'shared':
            require(state == 'pass', 'matched translation')
    for name, rows in old.items():
        for record in rows:
            key = dict(case=sample.name, width_mm=sample.width, **labels(off),
                       model=record['model'])
            if 'margin' in record:
                key['margin'] = record['margin']
            require({k: str(v) for k, v in record.items()} == saved('r383/'+name, **key),
                    'changed R383 '+name)
    return old


def compare(sample, off, model, old, result):
    """An unchanged facing section drops out of the difference exactly."""
    def select(rows):
        item, = (r for r in rows if r['model'] == model)
        return item

    common, other = select(old['response']), select(result['response'])
    a, b = select(old['summary']), select(result['summary'])
    require(common['delta_facing'] == other['delta_facing'] and
            common['scale'] == other['scale'], 'changed facing section or calibration')
    shift = other['delta_pct']-common['delta_pct']
    far_span = common['delta_far']-other['delta_far']
    require(shift == common['scale']*far_span, 'far reversal')
    if off == ZERO:
        require(all(a[k] == b[k] for k in a), 'changed zero limits')
    ratios = amplification(common['delta_pct'], other['delta_pct'],
                           F(common['cost']), F(other['cost']))
    return dict(**sample.meta(), **assignment(off), model=model, baseline=a['baseline'],
                equal_change=a['delta_pct'], equal_cost=common['cost'], equal_pct=a['pct'],
                equal_low=a['low_pct'], equal_high=a['high_pct'], equal_decision=a['decision'],
                opposite_change=b['delta_pct'], opposite_cost=other['cost'], opposite_pct=b['pct'],
                opposite_low=b['low_pct'], opposite_high=b['high_pct'], opposite_decision=b['decision'],
                far_span=far_span, shift_points=shift, **ratios)
