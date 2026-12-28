"""R425 independent proof. Sweep the magnitude LAST to compare every compatible bound.

The cells from ring_exact_lag_cycles alone answer a fixed offset. They
cannot be accumulated across different center reports. Here we keep
the same (δ,a,b) while the shared magnitude moves from zero to h.
"""
from bisect import bisect_left
from fractions import Fraction as F
from functools import cache
from itertools import combinations, pairwise
from math import gcd, lcm

from tests.ring_exact_lag_cycles import DIRECTIONS, MASK, WIDTH, decisions, old, planes


def normalize(row):
    """Canonical equation for a contact. Discard only planes missing the parameter box."""
    if not any(row):
        return None
    if len(row) in (3, 4):
        c, m, l, *rest = row
        r = rest[0] if rest else 0
        corners = (-l-r, -l+r, l+r)
        low = c+min(m, 0)+min(corners)
        high = c+max(m, 0)+max(corners)
        if high < 0 or low > 0 or m and (low == 0 or high == 0):
            return None
    if len(row) == 2:
        c, m = row
        if not m or not 0 < F(-c, m) < 1:
            return None
    sign = next(t for t in reversed(row) if t)
    scale = gcd(*row)*(1 if sign > 0 else -1)
    return tuple(a//scale for a in row)


def project(rows):
    """Changes of order of two levels, plus all conditions independent of this variable."""
    cuts = set()
    levels = set()
    for row in rows:
        if row[-1]:
            levels.add(row)
        elif (cut := normalize(row[:-1])):
            cuts.add(cut)
    for left, right in combinations(levels, 2):
        new = tuple(left[-1]*b-right[-1]*a for a, b in zip(left[:-1], right[:-1], strict=True))
        if (cut := normalize(new)):
            cuts.add(cut)
    return sorted(levels), cuts


@cache
def projection():
    rows = {(c, m, l, r, n) for c, m, n, l, r in planes()}
    # Include both walls of each coordinate and the singleton boundary u = v.
    rows.update([(0, 0, 0, 0, 1), (-1, 0, 0, 0, 1), (1, 0, 0, 1, 0),
                 (-1, 0, 0, 1, 0), (1, 0, 1, 0, 0), (-1, 0, 1, 0, 0), (0, 0, -1, 1, 0)])
    magnitudes, rows = project({normalize(t) for t in rows})
    upper, rows = project(rows)
    lower, rows = project(rows)
    roots = sorted(F(-c, m) for c, m in rows)
    return roots, lower, upper, magnitudes


def reports():
    """Exact integer multiples of (h,w,a,b). Keep every contact and open piece."""
    roots, lower, upper, _ = projection()
    if any(r not in (1, 2) for c, m, l, r in upper):
        raise ValueError('unexpected denominator in upper levels')
    for x in old.cuts(roots)[1:-1]:
        for u in old.cuts((F(-c-m*x, l) for c, m, l in lower), -1):
            # Two factors of two cover upper-endpoint levels and their midpoints.
            h = lcm(u.denominator, x.denominator)*4
            a, w = int(u*h), int(x*h)
            cuts = {h, a}
            for c, m, l, r in upper:
                edge = -(c*h+m*w+l*a)//r
                if a < edge < h:
                    cuts.add(edge)
            last = None
            for b in sorted(cuts):
                if last is not None:
                    yield h, w, a, (b+last)//2
                yield h, w, a, b
                last = b


@cache
def events():
    """Separate fixed tests from strict tests turning off or on at a magnitude."""
    static, dynamic = [], {}
    for i, (c, m, n, l, r) in enumerate(planes()):
        if n == 0:
            static.append((c, m, l, r, 1 << i))
        else:
            if abs(n) != 1:
                raise ValueError('unexpected lag slope')
            k = tuple(-n*t for t in (c, m, l, r))
            dynamic.setdefault(k, [0, 0])[int(n > 0)] |= 1 << i
    return static, [(*key, down, up) for key, (down, up) in dynamic.items()]


def sequence(h, w, a, b, *, levels=False, with_cuts=False):
    """Truth sets in order. At a tie, remove falling bits BEFORE adding rising bits."""
    static, dynamic = events()
    current = 0
    for c, m, l, r, bit in static:
        if c*h+m*w+l*a+r*b > 0:
            current |= bit
    changes = {0: (0, 0), h: (0, 0)}
    for c, m, l, r, down, up in dynamic:
        val = c*h+m*w+l*a+r*b
        if val > 0:
            current |= down
        if val < 0:
            current |= up
        if 0 <= val <= h:
            i, j = changes.get(val, (0, 0))
            changes[val] = (i | down, j | up)
    if levels:
        cuts = sorted(changes)
        return sorted(list(map(F, cuts))+[F(i+j, 2) for i, j in pairwise(cuts)])
    ordered = [current]
    for t in sorted(changes):
        off, on = changes[t]
        if t:
            ordered.append(current)
            current &= ~off
            ordered.append(current)
        current |= on
    return (tuple(ordered), sorted(changes)) if with_cuts else tuple(ordered)


@cache
def sequences():
    paths = {}
    total = lifted = 0
    for p in reports():
        total += 1
        codes = sequence(*p)
        lifted += len(codes)
        paths.setdefault(codes, p)
    return paths, total, lifted


@cache
def outcomes():
    """Accumulate exact matches and all earlier exact reports for each sign separately."""
    data = decisions()
    paths, _, _ = sequences()
    seen = {}
    visited = set()
    count = 0
    for codes, p in paths.items():
        visited.update(codes)
        allowed = {}
        union = previous = 0
        if data[codes[0]] != (0, 0):
            raise ValueError('zero-lag control')
        for j, code in enumerate(codes[1:], 1):
            exact, sign = data[code]
            if j == len(codes)-1:
                # Opposite raw half steps agree. Only the negative answer is possible here.
                if exact >> WIDTH != exact & MASK:
                    raise ValueError('half-step disagreement')
                exact &= MASK
            union |= exact
            if (union | previous) & ~sign:
                raise ValueError('a common lag failed the sign test or the bound was not nested')
            previous = sign
            for i, label in enumerate(DIRECTIONS):
                last = j == len(codes)-1 and label == 'positive'
                if not last:
                    allowed.setdefault((label, (exact >> (WIDTH*i)) & MASK), j)
                count += j-int(last)
            # Two magnitudes in one open piece have the same decisions, so the
            # diagonal also represents the case where the bound lies further right.
            for (label, fixed), first in allowed.items():
                shift = WIDTH if label == 'positive' else 0
                key = (label, fixed, (union >> shift) & MASK, (sign >> shift) & MASK)
                seen.setdefault(key, (p, first, j))
    if visited != data.keys():
        raise ValueError('two projection orders do not cover the same truth sets')
    return seen, count


def cases():
    """One exact rational input per joint outcome. Store inputs only, never answers."""
    for (label, *_), (p, first, last) in outcomes()[0].items():
        h, w, a, b = p
        scale = 2*h+w
        magnitudes = sequence(*p, levels=True)
        yield (F(2*h, scale), F(a, scale), F(b, scale),
               DIRECTIONS[label]*magnitudes[first]/scale, magnitudes[last]/scale)


def text():
    return 'delta\ta\tb\tlambda\tnu\n'+''.join('\t'.join(map(str, p))+'\n' for p in cases())


@cache
def track(d, a, b):
    """At a given center report, reconstruct every contact and adjacent open piece."""
    scale = lcm((d/2).denominator, (1-d).denominator, a.denominator, b.denominator)
    p = tuple(int(t*scale) for t in (d/2, 1-d, a, b))
    cuts = [z/scale for z in sequence(*p, levels=True)[::2]]
    results = [decisions()[code] for code in sequence(*p)]
    prefix = 0
    values = []
    for i, (exact, prior) in enumerate(results):
        if i == len(results)-1:
            exact &= MASK
        prefix |= exact
        values.append((exact, prefix, prior))
    return cuts, values


def answers(d, a, b, lag, bound):
    """Independent masks for an arbitrary reader call using the cycle solution."""
    if d <= F(2, 3) or d == 1 or lag == 0:
        return 0, 0, 0
    cuts, rows = track(d, a, b)

    def index(x):
        i = bisect_left(cuts, x)
        return 2*i-int(x != cuts[i])

    shift = WIDTH if lag > 0 else 0
    exact = rows[index(abs(lag))][0]
    _, union, prior = rows[index(bound)]
    return tuple((m >> shift) & MASK for m in (exact, union, prior))


def plans(codes):
    """Before the lag has been read, require one choice to work for any answer."""
    lookup = decisions()
    common = 0
    for j, code in enumerate(codes):
        exact, prior = lookup[code]
        common |= (exact & MASK) | (exact >> WIDTH)
        yield j, (common, (prior & MASK) | (prior >> WIDTH))


@cache
def advance():
    """A representative center and bound for each pair of four masks, including ν = 0."""
    outcomes = {}
    for codes, point in sequences()[0].items():
        for j, answer in plans(codes):
            outcomes.setdefault(answer, (point, j))
    return outcomes


def plan_cases():
    for (h, w, a, b), j in advance().values():
        scale = 2*h+w
        v = sequence(h, w, a, b, levels=True)[j]
        yield F(2*h, scale), F(a, scale), F(b, scale), v/scale


def plan_text():
    return 'delta\ta\tb\tnu\n'+''.join('\t'.join(map(str, p))+'\n' for p in plan_cases())


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', action='store_true', help='before reading the lag')
    print(plan_text() if parser.parse_args().plan else text(), end='')
