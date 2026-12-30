"""Fixed inputs for the R432 calibration examples. No outcomes here."""
from fractions import Fraction as F

from .ring_lag_steps import Answer, H, NEG, POS, Step, UNRESOLVED, wrap
from .ring_lag_steps_audit import Target

A = F('-.35'), F('-.25'), F('.25')
B = F('-.001'), F('.001'), F('.2')
TINY = F(1, 10**18)
N, U, P = NEG, UNRESOLVED, POS


def exact(x, first, second):
    x = F(x)
    return Step(x, x, Answer(first, wrap(x), F(0)), Answer(second, -x, F(0)))


def bracket(lo, hi, u, c, r, v, d, t):
    return Step(F(lo), F(hi), Answer(u, F(c), F(r)), Answer(v, F(d), F(t)))


def report(case, direction, ell, eta):
    return Target(*case, direction, F(ell), F(eta))


def scenarios():
    """Each case has its own history. A repeated step never reuses an unknown x."""
    a = report(A, N, '-.175', '.0255')
    b = report(B, U, '.35', '.25')
    floor = bracket('.10', '.20', U, '.175', '.025', U, '-.15', '.05')
    stop = exact('.20', P, N)
    yield 'A-before', (), a
    yield 'A-paired', (floor, stop), a
    yield 'A-floor', (floor,), a
    yield 'A-exact', (exact('.15', U, U), stop), a
    yield 'A-below', (exact(F('.15')-TINY, U, U), stop), a
    yield 'A-limit', (floor, exact('.2005', P, N)), a
    yield 'A-impossible', (exact('.2005', U, U),), a
    yield 'A-isolated', (exact('.05', P, N),), report(A, N, '-.175', '.025')
    seam = report(A, U, -H, '.15')
    box = exact('.20', U, U), exact('.30', P, N)
    yield 'A-both', box, seam
    yield 'A-negative-only', (*box, exact('.25', P, U)), seam
    yield 'A-positive-only', (*box, exact('.25', U, N)), seam

    low = exact('.10', U, U)
    cap = bracket('.15', '.25', P, '.175', '.025', N, '-.2', '.05')
    higher = bracket('.15', '.25', P, '.175', F('.025')+TINY, N, '-.2', '.05')
    yield 'B-before', (), b
    yield 'B-paired', (low, cap), b
    yield 'B-exact', (low, stop), b
    yield 'B-above', (low, higher), b
    yield 'B-reached', box, b
    yield 'B-more-error', box, report(B, U, '.35', '.251')
    yield 'B-reflected', box, report(B, U, '-.35', '.25')
    yield 'B-impossible', (low, cap), report(B, U, '-.2', 0)
    yield 'B-strict', (low, cap), report(B, N, '-.2', 0)
    yield 'B-one-point', (low, bracket('.15', '.25', P, '.175', '.025', N, '-.225', '.025')), b
    yield 'B-no-point', (low, bracket('.15', '.25', P, '.175', '.025', N, '-.225',
                                     F('.025')-TINY)), b

    increasing = bracket('.05', '.30', U, '.175', '.125', N, '-.175', '.125')
    decreasing = bracket('.05', '.30', P, '.175', '.125', U, '-.175', '.125')
    yield 'B-ordered', (increasing,), b
    yield 'B-reverse', (decreasing,), b
    yield 'B-repeat', (increasing, increasing), b
    yield 'B-contradiction', (increasing, decreasing), b
    yield 'B-exact-conflict', (stop, exact('.20', U, U)), b
    yield 'B-different', (bracket('.10', '.15', U, '.125', '.025', N, '-.125', '.025'),
                          bracket('.20', '.25', U, '.225', '.025', N, '-.225', '.025')), b
    yield 'B-step-outside', (bracket('.15', '.15', U, '.16', 0, N, '-.16', 0),), b
    yield 'B-three-pieces', (bracket(0, H, P, '-.30', '.35', U, '.10', '.35'),), b
    yield 'B-three-reflected', (bracket(0, H, U, '-.10', '.35', N, '.30', '.35'),), b
    yield 'B-half-option', (bracket('.1', H, U, '.25', '.15', U, '-.25', '.15'),), b
    yield 'B-wrong-sign', (bracket(0, H, N, -H, 0, U, 0, 0),), b

    zero = exact(0, U, U)
    small = exact(TINY, P, N)
    for label, case in (('A', A), ('B', B)):
        yield label+'-near-zero', (zero, small), report(case, U, 0, TINY)
        yield label+'-at-zero', (zero, small), report(case, U, 0, 0)
    yield 'zero-negative', (exact(0, N, U),), report(B, U, 0, 0)
    half = F(0), F(0), H
    for label, first, second, d in (('negative', N, N, N), ('unresolved', U, U, U),
                                    ('opposite', P, N, N), ('mismatch', N, U, U),
                                    ('positive-target', N, N, P)):
        yield 'half-'+label, (exact(H, first, second),), report(half, d, -H, 0)
    yield 'beside-half', (exact(H, N, N),), report(half, P, -H, TINY)
    yield 'zero-bound', (zero,), report((-H, H, F(0)), U, -H, H)
    yield 'zero-miss', (zero,), report((-H, H, F(0)), U, -H, H-TINY)
    yield 'full-error', (bracket(0, H, U, 0, H, N, 0, H),), report((-H, H, H), U, 0, H)
    for number, s in (('22', F('.35')), ('1893', F('-.35'))):
        t = report((s, s, F('.2')), U, '.075', '.0755')
        yield 'fixed-'+number, (exact('.15', P, N),), t
        yield 'fixed-'+number+'-above', (exact(F('.15')+TINY, P, N),), t
