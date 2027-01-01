"""R437. Fixed R436 histories, readings and individual allowances (µm)."""
from fractions import Fraction as F

from .ring_lag_readings_cases import scenarios as originals

EXTRA = frozenset((
    'A-middle', 'B-middle', 'B-shared', 'B-shared-line', 'four-counts',
    'B-open-limit', 'B-open-reverse', 'displaced-band', 'A-isolated',
    'B-isolated', 'B-singleton', 'full-change-swap',
))


def scenarios():
    """Identifier, original name, pairs, mismatch, radius, readings, ε₀, target."""
    for name, h, k, r, c, t in originals():
        errors = {F(0)}
        if r:
            errors.add(F('.010'))
        if name in EXTRA:
            errors.update((F('.005'), F('.015'), F('.020'), F('.030'), F(1, 10**18), 2*r))
        for e in sorted(errors):
            yield name+('@'+str(e) if e else ''), name, h, k, r, c, e, t
