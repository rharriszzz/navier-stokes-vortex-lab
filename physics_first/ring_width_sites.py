"""Exact decisions on the positive, decreasing signed errors at fixed grid sites."""
from fractions import Fraction
from itertools import pairwise

from .ring_assumed_width import exact_value, isolate
from .ring_calibration import Interval
from .ring_mixed import H
from .ring_radius import require


def inequalities(percentages, margins):
    """Prove the branch and direction first, without requiring a target crossing."""
    require(len(percentages) == len(margins) == 3, 'three controls required')
    for p, m in zip(percentages, margins, strict=True):
        require(p.sign == 'positive', 'positive branch not established')
        require(Interval(1., 1., 1.)-abs(p) == m, 'changed margin')
    for left, right in pairwise(percentages):
        require((right-left).sign == 'negative', 'decrease not established')

    center, low, high = [tuple(Fraction(getattr(m, k)) for m in margins)
                         for k in ('value', 'low', 'high')]
    result = {'central': center}
    for name, edge, direction in [('low', low, -1), ('high', high, 1)]:
        for test, sign in [('miss', 1), ('pass', -1)]:
            result[test+'_'+name] = tuple(
                m + 4*sign*direction*(x-m) for m, x in zip(center, edge, strict=True))
    return result


def crossing(test, controls):
    """Locate a strictly increasing quadratic's only possible zero on [0, h]."""
    a, b, c = map(Fraction, controls)
    require(a < b < c, 'non-increasing decision test')
    if a > 0 or c < 0:
        status = 'positive' if a > 0 else 'negative'
        lo = hi = None
    elif a == 0 or c == 0:
        status = 'endpoint'
        lo = hi = 0. if a == 0 else H
    else:
        status = 'interior'
        lo, hi = isolate((a, b, c))
    return dict(test=test, status=status, lower_mm=lo, upper_mm=hi,
                **{f'control_{i}': str(x) for i, x in enumerate((a, b, c))}, boundary='')


def boundaries(tests):
    """Mark the first end of a miss and last start of a pass, if they exist."""
    rows = {k: crossing(k, v) for k, v in tests.items()}
    if rows['central']['lower_mm'] is not None:
        rows['central']['boundary'] = 'central'
    for name, op, blocking in (('miss', min, 'positive'), ('pass', max, 'negative')):
        pair = [rows[name+'_'+k] for k in ('low', 'high')]
        if any(r['status'] == blocking for r in pair):
            continue
        roots = [r for r in pair if r['lower_mm'] is not None]
        if roots:
            chosen = op(roots, key=lambda r: r['lower_mm'])
            for other in roots:
                if other is chosen or tests[other['test']] == tests[chosen['test']]:
                    continue
                earlier, later = sorted((chosen, other), key=lambda r: r['lower_mm'])
                require(earlier['upper_mm'] < later['lower_mm'], 'overlapping root brackets')
            chosen['boundary'] = name
    return list(rows.values())


def classify(tests, width):
    """Use the exact width fraction, including equality at a decision boundary."""
    mu = (Fraction(width)/Fraction(H))**2
    require(0 <= width <= H, 'width outside the cell')
    scores = {k: exact_value(v, mu) for k, v in tests.items()}
    passed = min(scores['pass_low'], scores['pass_high'])
    missed = max(scores['miss_low'], scores['miss_high'])
    require(passed <= scores['central'] <= missed, 'inverted decision limits')
    decision = 'pass' if passed > 0 else 'fail' if missed < 0 else 'unresolved'
    return dict(decision=decision, margin=float(scores['central']),
                pass_slack=float(passed), miss_slack=float(-missed))


def common_pass(sites, roots):
    """Intersect the monotone pass sets. The lower endpoint may be open or absent."""
    if any(classify(t, H)['decision'] != 'pass' for t in sites.values()):
        return dict(status='empty', limiting_site='', lower_mm=None, upper_mm=None)
    active = [r for r in roots if r['boundary'] == 'pass']
    needed = {k for k, t in sites.items() if classify(t, 0)['decision'] != 'pass'}
    require({r['site'] for r in active} == needed and len(needed) == len(active),
            'unexpected pass boundary')
    if not active:
        return dict(status='full', limiting_site='', lower_mm=0., upper_mm=0.)
    last = max(active, key=lambda r: r['lower_mm'])
    require(all(r is last or r['upper_mm'] < last['lower_mm'] for r in active),
            'unresolved order of limiting sites')
    return dict(status='open_left', limiting_site=last['site'],
                lower_mm=last['lower_mm'], upper_mm=last['upper_mm'])
