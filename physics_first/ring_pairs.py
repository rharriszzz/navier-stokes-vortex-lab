"""R385. Pair two recorded outline positions on one fixed velocity map.

Positions are integer micrometres. Flows and signed estimates use mm²/s.
The two contributions to the percentage change have opposite prefactors.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

from .ring_direction import down
from .ring_direction_forward import AGREE
from .ring_gain_forward import discrepancy
from .ring_map_check import saved_interval
from .ring_mixed import upper
from .ring_opposite import MODELS, clearance, opposite
from .ring_outline import classify, limits, normalization, propagate, strict
from .ring_outline_geometry import OFFSETS, ZERO, labels
from .ring_outline_measure import PRIMARY
from .ring_radius import require
from .ring_shear_inputs import saved
from .ring_velocity_margins import Margin

PAIRS = tuple(product(OFFSETS, repeat=2))


def assignment(a: tuple, b: tuple) -> dict:
    """Facing a and far b, in the common x,z frame."""
    require(a in OFFSETS and b in OFFSETS, 'unlisted pair')
    if a == b:
        group = 'zero' if a == ZERO else 'equal'
    elif a == ZERO:
        group = 'far_only'
    elif b == ZERO:
        group = 'facing_only'
    else:
        group = 'opposite' if a == opposite(b) else 'different_axes'
    return dict(**labels(a), far_dx_um=b[0], far_dz_um=b[1],
                relative_dx_um=a[0]-b[0], relative_dz_um=a[1]-b[1],
                mean_dx_um=(a[0]+b[0])/2, mean_dz_um=(a[1]+b[1])/2, group=group)


def corner(values: dict, a: tuple, b: tuple) -> F:
    """Mixed difference of four completed measurements, with no rounding here."""
    return (F(values[a, b])-F(values[a, ZERO]))-(F(values[ZERO, b])-F(values[ZERO, ZERO]))


@dataclass(frozen=True)
class Result:
    summary: dict
    response: dict
    conditions: list


def resolve(meta, original, delta, cost):
    """Test both margins in both directions, preserving unresolved signs."""
    rows = []
    for name, m in strict(original, delta, cost).items():
        low, high = m.tests
        rev_low, rev_high = Margin(-m.center, -m.high, -m.low).tests
        rows.append(dict(**meta, margin=name, center=m.center, low=m.low, high=m.high,
                         minus=low, plus=high, miss_minus=rev_low, miss_plus=rev_high,
                         result=classify(m)))
    states = {r['result'] for r in rows}
    verdict = 'fail' if 'fail' in states else 'pass' if states == {'pass'} else 'unresolved'
    remaining = min(min(r['minus'], r['plus']) for r in rows)
    proof = clearance(rows)
    require((proof is None) == (verdict == 'unresolved'), 'strict clearance')
    return rows, dict(decision=verdict, strict_remaining=down(remaining), decision_clearance=proof)


def evaluate(row, scale, sample, sections, a, b, model) -> Result:
    """Carry each section's own cost. The zero row still has its original interval."""
    require(model in MODELS, 'unknown charge model')
    meta = dict(**sample.meta(), **assignment(a, b), model=model)
    factor, s = normalization(row, scale)
    original, estimate = (saved_interval(row, key) for key in ('pct', 'estimate'))
    f, g = sections['facing'], sections['far']
    front, back = f[a], g[b]
    x, y = front.net[PRIMARY], back.net[PRIMARY]
    df, db = x-f[ZERO].net[PRIMARY], y-g[ZERO].net[PRIMARY]
    charges = [getattr(item, model+'_cost') for item in (front, back)]
    for off, change, charge in zip((a, b), (df, db), charges, strict=True):
        require((change == charge == 0) if off == ZERO else charge > 0, 'section change cost')
    direct = F(front.common[PRIMARY])-F(back.common[PRIMARY])
    delta, cost, terms = propagate(scale, s, (df, db), charges, direct)
    change, extra, _ = propagate(factor, F(factor.value), (df, db), charges, direct)
    conditions, decision = resolve(meta, original, delta, cost)
    pct, lo, hi = limits(original, delta, cost)
    value, low, high = limits(estimate, change, extra)
    require(F(lo) <= s*(x-y)-100 <= F(hi) and F(low) <= F(factor.value)*(x-y) <= F(high),
            'weighted estimate outside interval')
    discrepancy(F(original.value)+delta, s*(x-y)-100, AGREE)
    if a == b == ZERO:
        require(delta == change == cost == extra == 0, 'changed baseline')
        sign = 'zero'
    else:
        state = classify(Margin(delta, delta-cost, delta+cost))
        sign = {'pass': 'positive', 'fail': 'negative'}.get(state, state)
    terms = dict(**meta, scale=s, low_scale=scale.low, high_scale=scale.high,
                 delta_facing=df, delta_far=db, direct=direct, facing_cost=charges[0],
                 far_cost=charges[1], **terms, delta_pct=delta, delta_estimate=change,
                 estimate_cost=float(extra))
    summary = dict(**meta, assumed_mm=row['assumed_mm'], baseline=original.value,
                   facing=float(x), far=float(y), contrast=float(x-y), delta_facing=float(df),
                   delta_far=float(db), delta_contrast=float(df-db), estimate=value,
                   low_estimate=low, high_estimate=high, delta_estimate=float(change),
                   low_delta_estimate=down(change-extra), high_delta_estimate=upper(change+extra),
                   delta_pct=float(delta), low_delta=down(delta-cost), high_delta=upper(delta+cost),
                   change_sign=sign, pct=pct, low_pct=lo, high_pct=hi, **decision)
    return Result(summary, terms, conditions)


def compare_previous(result: Result, a: tuple, b: tuple):
    """Check every saved field. Zero belongs to both archives but appears once."""
    for stage, applies in [('r383', a == b), ('r384', b == opposite(a))]:
        if not applies:
            continue
        for name, records in [('response', [result.response]), ('summary', [result.summary]),
                              ('conditions', result.conditions)]:
            for r in records:
                key = {k: r[k] for k in ('case', 'width_mm', 'dx_um', 'dz_um', 'model')}
                if 'margin' in r:
                    key['margin'] = r['margin']
                prior = saved(stage+'/'+name, **key)
                require(all(('' if r[k] is None else str(r[k])) == v for k, v in prior.items()),
                        'changed '+stage+' '+name)


def cancellation(results: dict, a: tuple, b: tuple) -> dict:
    """Compare a pair with its two singles, including their own uncertainty.

    A pass can hide a miss from one trace alone. A large shift can also be
    hidden by the original bias. Do not infer either fact from signs alone.
    """
    pair, front, back = results[a, b], results[a, ZERO], results[ZERO, b]
    q = pair.response
    x, y = (r.response['delta_pct'] for r in (front, back))
    require(x == q['scale']*q['delta_facing'] and y == -q['scale']*q['delta_far']
            and x+y == q['delta_pct'], 'single shift contributions')
    passed = pair.summary['decision'] == 'pass'
    first, second = (r.summary['decision'] for r in (front, back))
    states = {first, second}
    hidden = passed and 'fail' in states
    if hidden:
        require(x*y < 0, 'passing pair with reinforcing miss')
    cost = 4*F(q['cost'])
    large = passed and abs(x+y)-cost > 1
    if large:
        require((x+y)*F(pair.summary['baseline']) < 0, 'passing change reinforces bias')
    if x == y == 0:
        role = 'zero'
    elif x*y == 0:
        role = 'single'
    else:
        role = 'cancel' if x*y < 0 else 'reinforce'
    return dict(case=q['case'], width_mm=q['width_mm'], **assignment(a, b), model=q['model'],
                facing_points=x, far_points=y, total_points=x+y, direction=role,
                facing_alone=first, far_alone=second, decision=pair.summary['decision'],
                hides_single_miss=hidden, single_unresolved=passed and 'unresolved' in states,
                low_magnitude=down(max(0, abs(x+y)-cost)), high_magnitude=upper(abs(x+y)+cost),
                hides_large_change=large)
