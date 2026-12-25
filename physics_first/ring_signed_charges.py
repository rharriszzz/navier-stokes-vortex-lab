"""R374 angular and phase costs at the fixed full-square correction.

Retain the R374 formulas for the split checks. Rebuild positive costs
with exact reductions of stored harmonics as an additional guard.
"""
from fractions import Fraction as F

import numpy as np

from . import ring_slope_axes as axes
from .ring_fixed_rate import TURN_HIGH, integers
from .ring_gap_point import cost
from .ring_gap_width import FULL
from .ring_mixed import upper
from .ring_offsets import ANGLES, PHASES
from .ring_phase_chord import projection_guard
from .ring_radius import require


def harmonic_bounds(row):
    """Sum |Re| + |Im| and its two frequency-weighted forms in integer units."""
    parts, denominator = integers(np.stack((abs(row.real), abs(row.imag))))
    weights = parts[0]+parts[1]
    weights[1:] *= 2
    # Python integers keep the products exact even for very small high modes.
    indices = np.arange(len(row), dtype=object)
    return tuple(upper(F(x, denominator)) for x in
                 (sum(weights), weights @ indices, weights @ (indices*indices)))


def charges(curve, spectrum):
    """Bound angular sampling, assignment, and the chord between phase knots."""
    baseline = axes.charges(curve, spectrum)[FULL]
    guard = projection_guard(curve)
    radius = F(guard['radius'])
    speed = upper(radius+F(guard['first']))
    acceleration = upper(radius+F(guard['second']))
    contacts = 2*(int(2*(radius+F(guard['offset'])))+1)
    require(contacts >= baseline['contacts'] and guard['length'] == baseline['length'],
            'seam geometry')
    # Both sets of modes start at 2. The order is centered value times
    # the opposite rate center, then centered rate times the value center.
    rows = spectrum.modes[1]
    modes = len(rows)//2
    limits = axes.constants(modes+2)
    terms = []
    for i, row in enumerate(rows):
        u, v, w = harmonic_bounds(row)
        r, b, c, j = (F(limits[k][1, i]) for k in ('radius', 'slope', 'curvature', 'jump'))
        smooth = F(w)*r+2*F(v)*b*F(speed)+F(u)*(c*F(speed)**2+b*F(acceleration))
        terms.append(dict(kind='value' if i < modes else 'rate', mode=2+i % modes,
            size=u, first=v, second=w, smooth=upper(TURN_HIGH*smooth), jump=upper(F(u)*j),
            curvature=upper(F(u)*c)))

    def accumulate(key):
        return cost(*(r[key] for r in terms))

    smooth, jump, curvature = map(accumulate, ('smooth', 'jump', 'curvature'))
    contact = upper(F(jump)*contacts*F(speed))
    trap = upper(F(cost(smooth, contact))*(TURN_HIGH/ANGLES)**2/8)
    trapezoid = max(baseline['trapezoid'], trap)
    assignment = max(baseline['assignment'], upper(TURN_HIGH*F(curvature)/(8*PHASES**2)))
    seam = max(baseline['seam'], upper(F(jump)*F(guard['length'])/(4*PHASES)))
    between = max(baseline['between'], cost(assignment, seam))
    total = max(baseline['total'], cost(trapezoid, assignment, between))
    result = dict(speed=speed, acceleration=acceleration, contacts=contacts, length=guard['length'],
        smooth=smooth, jump=jump, curvature=curvature, contact=contact, trapezoid=trapezoid,
        assignment=assignment, seam=seam, between=between, total=total,
        original_knot=upper(baseline['trapezoid']+baseline['assignment']),
        original_total=baseline['total'])
    return result, terms
