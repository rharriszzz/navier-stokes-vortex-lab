"""R393. Compare two independent full evaluations of each listed change."""
from collections import Counter
from fractions import Fraction as F

from .ring_agreement_check import index
from .ring_direction import down
from .ring_flight import MODELS
from .ring_flight_check import rows
from .ring_loop import RESOLVED, strict_sign
from .ring_mixed import upper
from .ring_parity import direction
from .ring_radius import require
from .ring_remainder_measure import FIXED, scalar
from .ring_retrace import ASSIGNMENTS, COMPARISONS, EDGES
from .ring_sides import SIDES


def references():
    return {k: index(rows(n, k), 'case width_mm '+names) for n, k, names in [
        (392, 'sections', 'side first second'), (392, 'assignments', 'first second'),
        (392, 'comparisons', 'first second'), (391, 'components', 'side axis part model')]}


def delta(parts, i, j):
    require(i in range(5) and j in range(5), 'unknown endpoint')
    return FIXED if i == j else parts[j].minus(parts[i])


def pair(parts, i, j):
    require(i in range(25) and j in range(25), 'unknown assignment')
    (f, b), (g, c) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    return delta(parts['far'], b, c).minus(delta(parts['facing'], f, g))


def report(parts):
    a, b, r = parts.smooth, parts.jump, parts.remainder
    discrepancy = abs(a.value+b.value-r.value)
    extra = r.direct-a.direct-b.direct
    require(extra >= discrepancy, 'joint identity missing')
    gap = abs(a.value)-abs(b.value)
    result = dict(smooth=a.value, jump=b.value, remainder=r.value, smooth_cost=a.direct,
        jump_cost=b.direct, remainder_cost=r.direct, extra=extra, discrepancy=discrepancy,
        smooth_sign=direction(a), jump_sign=direction(b), remainder_sign=direction(r),
        larger=strict_sign(gap, a.direct+b.direct, not (a.direct+b.direct))['sign'],
        part_gap=down(gap-4*(a.direct+b.direct)), full_gap=down(gap-4*r.direct))
    return result


def compare(parts, old):
    local = scalar(old['predicted'], old['cost'])
    observed = F(old['observed'])
    r = parts.remainder
    require(observed == local.value+r.value and r.value == F(old['residual']), 'reconstruction')
    require(direction(local) == old['sign'], 'changed local sign')
    cost = local.direct+r.direct
    combined = scalar(observed, cost)
    gap = abs(local.value)-abs(r.value)
    result = dict(**report(parts), local=local.value, local_cost=local.direct, local_sign=direction(local),
        observed=observed, combined_cost=cost, combined_sign=direction(combined),
        low=down(observed-4*cost), high=upper(observed+4*cost),
        slope_gap=down(gap-4*cost), slope_dominates=strict_sign(gap, cost, not cost)['sign'])
    for m in MODELS:
        charge = F(old[m])
        measured = direction(scalar(observed, charge))
        difference = direction(scalar(r.value, charge+local.direct))
        require((measured, difference) == (old[m+'_sign'], old[m+'_residual']), 'old decisions')
        result[m] = charge
        result[m+'_sign'] = measured
        result[m+'_residual'] = difference
    return result


def evaluate(site, parts, earlier, tables):
    key = site['case'], site['width_mm']
    for side in SIDES:
        p = parts[side]
        for axis, (i, j) in zip('xz', [(1, 2), (3, 4)], strict=True):
            average = p[i].average(p[j])
            result = report(average)
            for m in MODELS:
                prior = earlier['components'][*key, side, axis, 'even', m]
                require(F(prior['center']) == average.remainder.value, 'even part')
                result[m] = F(prior['cost'])
                result[m+'_sign'] = prior['sign']
            tables['even'].append(dict(**site, side=side, axis=axis, **result))
        for i, j in EDGES:
            old = earlier['sections'][*key, side, str(i), str(j)]
            tables['sections'].append(dict(**site, side=side, first=i, second=j,
                                           **compare(delta(p, i, j), old)))
    for i, j in ((0, 0), *COMPARISONS):
        point = *key, str(i), str(j)
        shift = pair(parts, i, j)
        reverse = pair(parts, j, i)
        require(shift.remainder.reverse() == reverse.remainder, 'reversal')
        if not i:
            before = earlier['assignments'][point]
            tables['assignments'].append(dict(**site, first=i, second=j, decision=before['decision'],
                                               **compare(shift, before)))
        if i != j:
            before = earlier['comparisons'][point]
            tables['comparisons'].append(dict(**site, first=i, second=j, outcomes=before['outcomes'],
                band=before['band'], resolved=before['resolved'], two_points=before['two_points'],
                **compare(shift, before)))


def summary(tables):
    sections = tables['sections']
    pairs = tables['comparisons']
    for name, records in [('single', [r for r in sections if not r['first']]),
                          ('sections', sections), ('assignments', tables['assignments']),
                          ('comparisons', pairs),
                          ('open', [r for r in pairs if r['direct_sign'] == 'unresolved'])]:
        for m in MODELS:
            counts = Counter((r['combined_sign'] in RESOLVED, r[m+'_sign'] in RESOLVED)
                             for r in records)
            yield dict(group=name, model=m, total=len(records),
                fixed=sum(r['combined_sign'] == 'fixed' for r in records),
                smooth=sum(r['smooth_sign'] in RESOLVED for r in records),
                jump=sum(r['jump_sign'] in RESOLVED for r in records),
                larger_smooth=sum(r['larger'] == 'positive' for r in records),
                larger_jump=sum(r['larger'] == 'negative' for r in records),
                remainder=sum(r['remainder_sign'] in RESOLVED for r in records),
                slope_larger=sum(r['slope_dominates'] == 'positive' for r in records),
                both=counts[True, True], combined_only=counts[True, False],
                original_only=counts[False, True], neither=counts[False, False],
                opposite=sum({r['combined_sign'], r[m+'_sign']} == set(RESOLVED) for r in records),
                max_remainder=upper(max(abs(r['remainder'])+4*r['remainder_cost'] for r in records)))
