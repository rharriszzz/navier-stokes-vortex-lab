"""R436. Fixed independent observations on the linear scale, in acquisition order.

None in a tuple denotes an unobserved zero. No result or fitted position
is used to choose a reading. All lengths are in µm.
"""
from fractions import Fraction as F

from .ring_lag_sequence_cases import scenarios as previous
from .ring_lag_steps_cases import H, N, P, U, bracket, exact
from .ring_lag_zero_cases import anchor, directions, observed


def scenarios():
    """Name, position pairs, mismatch cap, fixed radius, readings and target."""
    prior = {n: (h, k, r, t) for n, h, k, r, t in previous()}
    zero, one, two = F(0), F('.01'), F('.02')
    for name, (h, k, r, t) in prior.items():
        yield name, h, k, r, (zero,)*len(h), t

    for name in ('A-middle', 'B-middle'):
        h, k, r, t = prior[name]
        for label, values in (
                ('only', (None, None, zero, None, None)),
                ('missing', (zero, zero, None, zero, zero)),
                ('plus', (zero, zero, one, zero, zero)),
                ('minus', (zero, zero, -one, zero, zero))):
            yield name+'-'+label, h, k, r, values, t

    for name in ('B-shared', 'four-counts'):
        h, k, r, t = prior[name]
        for label, values in (
                ('line', (one, one)), ('high', (two, two)), ('low', (-one, -one)),
                ('up', (zero, two)), ('down', (two, zero)), ('unread', (None, None))):
            yield name+'-'+label, h, k, r, values, t

    # A pair of resolved directions and a pair of unresolved ones.
    # The two locations must work with one common band.
    b = prior['B-middle'][-1]
    outer = observed(directions(P, N), '.16', '-.16')
    inner = observed(directions(U, U), '.15', '-.15')
    for label, values in (('common-band', (zero, zero)),
                          ('displaced-band', (-two, two)), ('partial-band', (zero, None))):
        yield label, (outer, inner), 2*two, two, values, b

    # One known reference followed by a split circular reading.
    reference = anchor(exact('.14', U, U), zero, zero)
    step = bracket('.14', '.22', P, '.18', 0, N, '.20', '.38')
    split = observed(step, ('.14', '.22'), '-.18')
    yield 'B-open-limit', (reference, split), 2*two, 2*two, (zero, -two), b
    yield 'B-open-reverse', (split, reference), 2*two, 2*two, (-two, zero), b
    h, k, r, t = prior['full-change']
    yield 'full-change-swap', h, k, r, (H, -H), t
