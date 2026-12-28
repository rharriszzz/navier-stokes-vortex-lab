"""R425. Check the report's short formulas directly against the cycle regions."""
from fractions import Fraction as F

from tests import ring_exact_lag_cycles as proof


def crossing(w, z, left, right, direction):
    """Exact matches when −w ≤ a < 0 < b ≤ w. All lengths in units of h."""
    t = 2-2*w
    high = z > w
    found = {key: set() for key in proof.COUNTS}
    for n, m, a, b in ((1425, 1577, left, right), (177, 481, right, left)):
        # Swap A and B under reflection. Only 'lower' breaks reflection symmetry.
        if direction == 'negative':
            fits = z < t+b or z > 2-w-a
            any_count = high and fits
            if high or w-a < z < a:
                found['none'].add(n)
            found['none'].add(m)
            if fits:
                found['two'].add(m)
            if z < b or z > 2-w-a or z > w-a and z < t+b:
                found['all'].add(m)
        else:
            if high or z < t or z > 2-w-a:
                found['none'].add(n)
            found['none'].add(m)
            any_count = high and (z < w+a or z > 2*w-b)
            if any_count:
                found['two'].add(m)
                found['all'].add(m)
        if any_count:
            found['two'].add(n)
            found['all'].add(n)
    a, b = left, right
    if direction == 'negative':
        lower = {
            1425: high,
            1577: True,
            177: high and (z < t+a or z < w+b) or w-b < z < b,
            481: z < t+a or z > 2-w-b or high or w-b < z < b,
        }
    else:
        lower = {
            1425: high or z < min(b, t) or 2-w-a < z < w,
            1577: z != w,
            177: high and (z < w+b or z < t) or z < min(b, t) or z > 2*w-a or 2-w-b < z < b,
            481: high or z < b,
        }
    found['lower'] = {n for n in lower if lower[n]}
    return tuple(tuple(sorted(numbers)) for numbers in found.values())


def symmetric(e, lag):
    """Least counts for δ = 0.8 µm on [−e,e]. Here w = 1/2 in units of h."""
    w, z = F(1, 2), abs(lag)
    if not z:
        return (0,)*3
    if lag < 0:
        hidden = 4 if e <= z <= w-e else None
        if z > w:
            return hidden, None, None
        extra = w-e < z < e
        return hidden, 2 if extra else 0, 1 if extra else 0
    if w < z < w+e or 1-e < z < 1:
        return (None,)*3
    known = 1 if e <= z <= w else 2
    return 1 if z == w else 2, known, known


def verify():
    """Use the whole grid so the symmetric and singleton faces are included."""
    data = proof.decisions()
    singles = central = half = zero = mirror = 0
    for w, z, grid, fixed, left, right in proof.sweep():
        t = 2-2*w
        for i, a in enumerate(grid):
            exact, prior = data[fixed | left[i] | right[i]]
            if w >= F(1, 2):
                good = a < -w and a > z-t or a > w and a < t-z
                expected = ((1577,) if a < 0 else (481,)) if z and good else ()
                if proof.unpack(exact, 'all') != expected or proof.unpack(exact >> proof.WIDTH, 'all'):
                    raise ValueError('exact center', w, z, a)
                singles += 1
            elif abs(a) == 1:
                if (1425 in proof.unpack(exact >> proof.WIDTH, 'all')) != (w < z < 1-w):
                    raise ValueError('half shift', w, z, a)
                half += 1
            if not a:
                if (exact, prior) != (0, 0):
                    raise ValueError('zero shift')
                zero += 1
            if not -w <= a < 0 or not z:
                continue
            for j, b in enumerate(grid):
                if not 0 < b <= w:
                    continue
                exact, _ = data[fixed | left[i] | right[j]]
                for k, (direction, s) in enumerate(proof.DIRECTIONS.items()):
                    actual = tuple(proof.unpack(exact >> (proof.WIDTH*k), key) for key in proof.COUNTS)
                    expected = crossing(w, z, -a, b, direction)
                    if actual != expected:
                        raise ValueError('central', w, z, a, b, direction, expected, actual)
                    central += len(proof.COUNTS)
                    if w != F(1, 2) or -a != b or s*z == 1:
                        continue
                    pools = (set(proof.NUMBERS), set(proof.NUMBERS)-{481, 1577}, {1425})
                    least = tuple(next((size for size, mask in zip((0, 1, 2, 4), actual, strict=True)
                                        if not pool.intersection(mask)), None) for pool in pools)
                    if least != symmetric(b, s*z):
                        raise ValueError('symmetric', b, s*z, least)
                    mirror += 1
    return singles, central, half, zero, mirror


def through(h, w, a, b):
    """For ν > w, when does saving the value resolve a sign-only failure?"""
    t = 2*h-2*w
    if a == b:
        return h if -2*w <= a < -w and -t < a <= w-t else w
    if -2*w <= a < b <= w-t:
        return min(-b, 2*h-w+a)
    return w


def check_plans():
    """Verify the exact conditions for a choice made before seeing any lag answer."""
    from tests import ring_exact_lag_sweep as sweep

    # Every boundary in the shorter rule must already have been swept.
    _, left, right, events = sweep.projection()
    for c, m in ((0, -1), (0, -2), (2, -2), (2, -3)):
        if (sweep.normalize((c, m, 0, 1)) not in right or
                sweep.normalize((c, m, -1)) not in left):
            raise ValueError('center boundary missing from projection')
    if (0, 0, -1, 1) not in right:
        raise ValueError('singleton boundary missing')
    for row in ((0, -1, 0, 0, 1), (0, 0, 0, 1, 1), (-2, 1, -1, 0, 1)):
        c, m, a, b, n = row
        if row not in events or (c, m, -b, -a, n) not in events:
            raise ValueError('bound contact missing from projection')

    def rescues(codes):
        saved = [[], [], []]
        for i, answer in sweep.plans(codes):
            for j, (old, new) in enumerate(least(answer)):
                if new != old:
                    if j == 0 or (old, new) != (5, 4):
                        raise ValueError('unexpected change in minimum', j, old, new)
                    saved[j].append(i)
        return saved[1:]

    def cost(value, pool):
        return next((n for n, key in zip((0, 1, 2, 4), proof.COUNTS, strict=True)
                     if not pool.intersection(proof.unpack(value, key))), 5)

    def least(answer):
        if answer not in choices:
            common, prior = answer
            choices[answer] = [(cost(prior, pool), cost(common, pool)) for pool in groups]
        return choices[answer]

    groups = (set(proof.NUMBERS), set(proof.NUMBERS)-{481, 1577}, {1425})
    choices, seen = {}, {}
    count = lifted = 0
    for h, w, a, b in sweep.reports():
        codes, cuts = sweep.sequence(h, w, a, b, with_cuts=True)
        if codes not in seen:
            seen[codes] = rescues(codes)
        left_limit = through(h, w, a, b)
        other_limit = through(h, w, -b, -a)
        for actual, limit in zip(seen[codes], (max(left_limit, other_limit), left_limit), strict=True):
            predicted = list(range(2*cuts.index(w)+1, 2*cuts.index(limit)+1)) if limit > w else []
            if actual != predicted:
                raise ValueError('prospective minimum', h, w, a, b, actual, predicted)
        count += 1
        lifted += len(codes)
    return count, lifted, len(seen), len(choices)
