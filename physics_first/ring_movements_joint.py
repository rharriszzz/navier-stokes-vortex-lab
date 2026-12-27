"""Cover simultaneous R403 contacts by exact assignments and strict exclusions.

Reuse R399's rational solver at two bounds on √3. Only a substituted
assignment or a separating integral combination of equations can decide
a group. Neither a rounded optimum nor pairwise compatibility suffices.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt, lcm

from .ring_allowance import largest, minimum
from .ring_contact import scaled
from .ring_movements import Assignment, POSITIONS, combine
from .ring_radius import require
from .ring_separation import Projection, ZERO


@dataclass(frozen=True)
class Exclusion:
    weights: tuple[int, ...]   # two per ordered link, facing then far
    gap24: Projection         # positive separation at scale 24

    def support(self, keys):
        return frozenset(k for i, k in enumerate(sorted(keys))
                         if any(self.weights[2*i:2*i+2]))


def interpolate(problem, ends):
    """Interpolate errors in the radical, preserving all affine constraints."""
    (a, ea), (b, eb) = ends
    coeffs = []
    for lo, hi in zip(ea, eb, strict=True):
        slope = (hi-lo)/(b-a)
        coeffs.append((lo-a*slope, slope))
    if problem == 'original':
        # Equations already identify both coordinate zeros in column 0.
        coeffs[5] = coeffs[0]
    d = lcm(*(v.denominator for pair in coeffs for v in pair))
    return Assignment(tuple(Projection(int(d*x), int(d*z)) for x, z in coeffs), d)


def solve(problem, rows, h12):
    """Solve rows·(centers + errors) = 0, or prove a strict gap at this h."""
    require(problem in ('pairs', 'original') and h12 >= ZERO, 'invalid problem or bound')
    require(all(len(c) == 10 and (problem != 'original' or not c[5]) for c in rows),
            'expected merged original')
    # Units below are 1/48 µm. If an endpoint is on a different side of
    # a breakpoint, refine the bracket rather than rounding a decision.
    for digits in (3, 6, 12, 24):
        scale = 10**digits
        base = isqrt(3*scale*scale)
        ends = []
        for t in (F(base, scale), F(base+1, scale)):
            center = [24*(p.x+t*p.z) for p in POSITIONS]
            ans = minimum(rows, center, [1]*10)
            if ans.factor > h12.x+t*h12.z:
                column = [sum(w*a for w, a in zip(ans.weights, c, strict=True))
                          for c in zip(*rows, strict=True)]
                gap = scaled(combine(column), 24) - scaled(h12, sum(map(abs, column)))
                if gap > ZERO:
                    return Exclusion(ans.weights, gap)
                break
            ends.append((t, [v-x for v, x in zip(ans.values, center, strict=True)]))
        if len(ends) == 2:
            point = interpolate(problem, ends)
            point.check(problem, h12)
            require(all(combine(c, point.errors) == scaled(combine(c), -24*point.divisor)
                        for c in rows), 'inexact simultaneous readings')
            return point
    raise ValueError('no verified assignment or exclusion')


def cover(problem, choices, h12):
    """Cover all feasible subsets of the ordered contacts in one circulation product.

    A failed group must omit at least one order with a nonzero coefficient
    in its exclusion. Explore each such omission. A successful group also
    covers all its subsets. Delete redundant subsets only at the end.
    """
    require(all(c.h12 == h12 for c in choices.values()), 'mixed contact thresholds')
    pending, seen = [frozenset(choices)], set()
    hits, cuts = {}, {}
    while pending:
        group = pending.pop()
        if group in seen or any(group <= old for old in hits):
            continue
        seen.add(group)
        rows = [row for k in sorted(group) for row in choices[k].equations(problem)]
        answer = solve(problem, rows, h12 if group else ZERO)
        if isinstance(answer, Assignment):
            hits[group] = answer
        else:
            blocked = answer.support(group)
            require(len(blocked) >= 2, 'individually feasible contact excluded')
            cuts[group] = answer
            pending.extend(group-{k} for k in sorted(blocked, reverse=True))
    require(hits and set().union(*hits) == set(choices), 'incomplete coordinate cover')
    return {g: hits[g] for g in largest(hits)}, cuts
