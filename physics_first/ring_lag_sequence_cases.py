"""R435. Finite ordered histories on the R434 targets. All distances in µm."""
from fractions import Fraction as F

from .ring_lag_steps_cases import H, N, P, U, exact
from .ring_lag_zero import Pair
from .ring_lag_zero_cases import anchor, directions, observed, scenarios as previous


def _pin(value):
    z = F(value)
    return anchor(exact(0, U, U), z, z)


def scenarios():
    """Each example fixes both the radius and the mismatch cap before varying Δ."""
    original = {name: (history, k, t) for name, history, k, t in previous()}
    for name, (history, k, t) in original.items():
        r = H
        if name.startswith(('A-pin', 'B-pin', 'A-open', 'B-open')):
            r = F('.03')
        if name in ('B-shared', 'B-relaxed', 'B-reversed', 'B-repeat', 'B-positive',
                    'B-negative', 'four-counts', 'four-repeated', 'conflict', 'conflict-equal'):
            r = F('.02')
        yield name, history, k, r, t

    for key in ('B-shared', 'four-counts'):
        h, k, t = original[key]
        yield key+'-limit', h, k, F('.01'), t
    h, k, b = original['B-shared']
    yield 'pinned-zero', h, k, F(0), b
    yield 'B-margin', (observed(directions(P, U), '.10', ('-.14', '-.06')), h[1]), k, F('.02'), b
    h, k, c = original['four-counts']
    yield 'four-margin', (h[0], observed(directions(P, N), '.20', ('-.24', '-.16'))), k, F('.02'), c

    # The same five observations. Only the position of the informative
    # pair among the three interior checks changes. The ends stay fixed.
    for label, j in (('A', 0), ('B', 1)):
        h, k, t = original[label+'-pin']
        test, datum = h[j], h[1-j].step
        loose = Pair(datum)
        pin = anchor(datum, F(0), F(0))
        for pos, tag in enumerate(('near', 'middle', 'far')):
            inside = [loose]*3
            inside[pos] = test
            yield label+'-'+tag, (pin, *inside, pin), k, F('.03'), t
        soft = anchor(datum, F('-.01'), F('.01'))
        yield label+'-interval-ends', (soft, loose, test, loose, soft), k, F('.03'), t
        if label == 'B':
            yield 'B-singleton', (_pin('.02'), pin, test), k, F('.03'), t
            yield 'B-once', (pin, loose, test), k, F('.03'), t
            yield 'B-twice', (pin, loose, loose, test), k, F('.03'), t
        # Retain the contact readings. The exact calibration position
        # on the other pair requires z=0 at that observation.
        contact, cap, target = original[label+'-contact']
        pair = anchor(contact[1-j].step, F(0), F(0))
        events = (contact[j], pair) if j == 0 else (pair, contact[j])
        yield label+'-isolated', events, cap, F('.04'), target

    check = _pin(0)
    for key in ('A-stages', 'strict', 'half-open', 'forward-half', 'backward-half', 'zero'):
        h, k, t = original[key]
        yield key+'-from-zero', (check, *h), k, F('.15'), t

    # Distinct components at an intermediate observation. Do not fill
    # the gap or use two different middle positions at the two joins.
    (split,), k, t = original['gap']
    low, high = _pin('-.10'), _pin('.10')
    yield 'split-middle', (low, split, high), k, F('.10'), t
    yield 'split-repeat', (low, split, split, high), k, F('.10'), t
    yield 'full-change', (_pin(-H), _pin(H)), H, H, t

    # Both controls below omit position information. In the last example
    # the closed marginal admits a target that the history itself excludes.
    h, _, t = original['B-positive']
    yield 'unrestricted', tuple(Pair(o.step) for o in h), F(0), H, t
    yield 'missing-edge', (Pair(exact('.10', P, N)),), H, F('.02'), b
