"""Fixed R433 calibration inputs in µm. The maps and the drawings are unchanged."""
from fractions import Fraction as F

from .ring_lag_steps_cases import A, B, H, N, P, U, bracket, exact, report
from .ring_lag_steps_cases import scenarios as earlier


def scenarios():
    """Retain the 51 R432 inputs. Each additional case has its own observations."""
    yield from earlier()
    a = report(A, N, '-.175', '.0255')
    b = report(B, U, '.35', '.25')
    cap = exact('.20', P, N)
    low = exact('.10', U, U)

    # Same targets, with a narrower or a disconnected range of possible steps.
    floor = bracket('.10', '.20', U, '.185', '.015', U, '-.15', '.05')
    upper = bracket('.15', '.25', P, '.165', '.015', N, '-.20', '.05')
    yield 'A-margin', (floor, cap), a
    yield 'B-margin', (low, upper), b
    a_point = bracket('.13', '.20', U, '.17', 0, U, '.25', '.38')
    b_point = bracket('.15', '.22', P, '.18', 0, N, '.20', '.38')
    yield 'A-contact', (a_point, cap), a
    yield 'B-contact', (low, b_point), b
    yield 'A-stages', (bracket('.10', '.23', U, '.23', 0, U, '-.16', '.06'),), a
    yield 'B-only-negative', (bracket('.08', '.25', P, '.08', 0, N, '-.175', '.075'),), b

    # A lower and an upper requirement on the same edge, then on different
    # edges linked by a third pair. Magnitudes are independent across pairs.
    lower_m = bracket(0, '.35', P, '.31', 0, U, '-.175', '.175')
    upper_m = bracket(0, '.35', P, '.15', 0, N, '-.175', '.175')
    upper_p = bracket(0, '.35', P, '.175', '.175', U, '-.15', 0)
    mixed = bracket(0, '.35', U, '.175', '.175', N, '-.175', '.175')
    yield 'B-two-pairs', (lower_m, upper_m), b
    yield 'B-three-pairs', (lower_m, upper_p, mixed), b
    yield 'B-three-reversed', (mixed, upper_p, lower_m), b
    yield 'B-three-repeated', (mixed, upper_p, mixed, lower_m, upper_p), b

    # Either step can reach the wrap alone. Both directions use the true offset.
    yield 'forward-half', (bracket(0, H, N, -H, 0, U, '-.25', '.15'),), b
    yield 'backward-half', (bracket(0, H, P, '.25', '.15', N, -H, 0),), a
    yield 'half-or-ordinary', (bracket('.05', H, U, '.375', '.025', U, '-.16', '.04'),), b
    yield 'half-and-zero', (bracket(0, H, U, -H, 0, U, 0, 0),), report(A, U, -H, '.15')
    yield 'zero-and-half', (bracket(0, H, U, 0, 0, N, -H, 0),), report(B, U, 0, 0)
    yield 'both-orders', (bracket(0, H, U, '-.10', '.35', N, '.30', '.35'),
                          bracket(0, H, P, '-.30', '.35', U, '.10', '.35')), b

    for name, s in (('22', F('.35')), ('1893', F('-.35'))):
        fixed = report((s, s, F('.2')), U, '.075', '.0755')
        yield 'fixed-'+name+'-margin', (bracket('.12', '.18', P, '.15', '.03', N, '-.14', 0),), fixed
