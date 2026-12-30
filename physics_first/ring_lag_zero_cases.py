"""Fixed R434 examples on the existing maps. Lengths in µm."""
from fractions import Fraction as F

from .ring_lag_mismatch_cases import scenarios as earlier
from .ring_lag_steps_cases import A, B, H, N, P, TINY, U, bracket, exact, report
from .ring_lag_zero import Pair


def observed(step, plus, minus):
    def ends(v):
        return tuple(map(F, v)) if isinstance(v, tuple) else (F(v),)*2

    return Pair(step, ends(plus), ends(minus))


def directions(u, v):
    return bracket(0, H, u, 0, H, v, 0, H)


def anchor(step, lo, hi):
    """A position check at a known magnitude, with zero endpoints lo and hi."""
    x = step.lo
    return observed(step, (x+lo, x+hi), (lo-x, hi-x))


def scenarios():
    """Each history uses one fixed mismatch cap. Restrict only raw positions."""
    prior = {name: (s, t) for name, s, t in earlier()}
    (floor, cap), a = prior['A-paired']
    (low, upper), b = prior['B-paired']
    for label, radius in (('pin', F('.02')), ('open', F('.03'))):
        yield 'A-'+label, (observed(floor, '.17', '-.17'), anchor(cap, -radius, radius)), F('.06'), a
        yield 'B-'+label, (anchor(low, -radius, radius), observed(upper, '.18', '-.18')), F('.06'), b

    yield 'A-contact', (observed(prior['A-contact'][0][0], ('.13', '.2'), '-.17'),
                        Pair(cap)), F('.04'), a
    yield 'B-contact', (Pair(low), observed(prior['B-contact'][0][1], ('.15', '.22'), '-.18')), F('.04'), b
    yield 'A-stages', (observed(prior['A-stages'][0][0], ('.10', '.23'), '-.23'),), F('.13'), a
    yield 'A-interval', (observed(floor, ('.15', '.2'), '-.17'), Pair(cap)), H, a

    # A mixed pair and a resolved pair. Each has one exact raw endpoint.
    # The other endpoint is known to lie within a closed interval.
    stop = directions(P, N)
    pair_b = (observed(directions(P, U), '.11', ('-.15', '-.07')),
              observed(stop, ('.15', '.23'), '-.19'))
    yield 'B-shared', pair_b, F(0), b
    yield 'B-relaxed', pair_b, H, b
    yield 'B-reversed', pair_b[::-1], F(0), b
    yield 'B-repeat', (*pair_b, *pair_b), F(0), b
    yield 'B-positive', pair_b, F(0), report(B, P, '.1', 0)
    yield 'B-negative', pair_b, F(0), report(B, N, '-.2', 0)
    yield 'B-sum', (observed(stop, '.15', '-.15'),), F('.2'), b

    # Targets 140, 119 and 75 from the R431 archive. Retain their shift
    # intervals, true bounds, observed directions, readings and error radii.
    c = report((F('.05'), F('.225'), F('.2')), U, '-.3125', '.2875')
    d = report((F('-.15'), F('.025'), F('.2')), U, '-.3125', '.2875')
    e = report((F('-.35'), F('-.225'), F('.375')), U, '.3875', '.0375')
    pair_c = (observed(directions(U, N), (0, '.08'), '-.04'),
              observed(stop, '.21', ('-.25', '-.17')))
    yield 'four-counts', pair_c, F(0), c
    yield 'four-repeated', (pair_c[1], *pair_c), F(0), c
    yield 'four-sum', (observed(stop, '.125', '-.125'),), H, c
    yield 'different-maxima', (observed(stop, '.125', '-.125'),), H, d
    yield 'different-lists', (observed(stop, '.1125', '-.1125'),), H, d
    yield 'same-maxima', (observed(stop, '.3625', '-.3625'),), H, e

    left = anchor(low, F('.01'), F('.04'))
    right = anchor(low, F('.04'), F('.06'))
    yield 'touch', (left, right), H, b
    yield 'miss', (left, anchor(low, F('.04')+TINY, F('.06'))), H, b
    yield 'opposite', (left, anchor(low, F('-.04'), F('-.01'))), F(0), b
    yield 'strict', (Pair(exact('.15', U, U)), observed(stop, ('.1', '.22'), '-.14')), F(0), b
    yield 'gap', (observed(bracket(0, H, U, 0, H, U, '.20', '.35'), '.20', '-.20'),), H, b
    mixed = tuple(observed(directions(u, v), '.15', '-.15') for u, v in ((P, U), (U, N)))
    yield 'conflict', mixed, F('.04'), b
    yield 'conflict-equal', mixed, F(0), b
    yield 'wrong-reading', (Pair(prior['B-step-outside'][0][0]),), H, b

    zero = report(B, U, 0, 0)
    seam = report((-H, H, H), U, -H, 0)
    yield 'empty', (), H, b
    yield 'zero', (observed(directions(U, U), '.03', '.03'),), H, zero
    yield 'near-zero', (observed(directions(U, U), '.03', '.03'),), H, report(A, U, 0, TINY)
    yield 'zero-resolved', (observed(directions(P, U), '.03', '.03'),), H, zero
    yield 'at-radius-limit', (observed(exact(H, U, U), 2*H, 0),), F(0), seam
    yield 'outside-limit', (observed(exact(H, U, U), 2*H+TINY, TINY),), H, seam
    yield 'forward-half', (observed(directions(N, U), '.42', '-.23'),), F('.15'), b
    yield 'backward-half', (observed(directions(P, N), '.24', '-.41'),), F('.15'), a
    yield 'half-open', (observed(stop, H, '-.20'),), H, b
    yield 'half-unresolved', (observed(directions(U, U), H, '-.20'),), H, seam
    yield 'half-impossible', (observed(exact(H, P, N), H, -H),), H, seam
    yield 'half-or-ordinary', (observed(prior['half-or-ordinary'][0][0], '.38', '-.14'),), F('.28'), b
    for n in ('22', '1893'):
        (step,), t = prior['fixed-'+n+'-margin']
        yield 'fixed-'+n, (observed(step, '.14', ('-.17', '-.11')),), F('.04'), t
