"""A bound on the phase interpolation error of a signed contour integral."""
from fractions import Fraction as F
from math import fsum, sqrt

import numpy as np

from .ring_grid import TAU, partitions
from .ring_mixed import H, upper
from .ring_offsets import PHASES
from .ring_radius import require
from .ring_width_modes import PAIRS, mode_data


def projection_guard(curve, count=PHASES):
    """Bound the angular measure projecting into any translated phase bin.

    The radius is a constant plus harmonics. Bound the departure from the
    circle separately for speed and second derivative, in cells per radian
    and cells per radian squared. Four turn branches suffice by convexity.
    """
    require(isinstance(count, int) and count >= 2, 'phase bins')
    c = curve.c
    r = F(float(c[0].real))/F(H)
    rest = [(F(abs(float(v.real)))+F(abs(float(v.imag))))/F(H) for v in c[1:]]
    deviation = [sum((k+1)**n*a for k, a in enumerate(rest, 1)) for n in range(3)]
    speed = -upper(-(F(7, 10)*r-deviation[1]))
    bend = -upper(-(F(7, 10)*r-deviation[2]))
    require(speed > 0 and bend > 0, 'unresolved projection derivative')
    w = F(1, count)
    strips = int(2*(r+deviation[0])+w)+1
    fast = upper(2*strips*w/F(speed))
    single = upper(sqrt(upper(2*w/F(bend))))
    # On a turn branch, the inverse speed decreases away from its slow end.
    # The periodic mask is dominated on every prefix by w plus one extra bin.
    turns = upper(F(22, 7)*w+4*F(single))
    coarse = upper(F(fast)+4*strips*F(single))
    length = upper(F(fast)+F(turns))
    return dict(count=count, radius=float(r), offset=upper(deviation[0]),
                first=upper(deviation[1]), second=upper(deviation[2]), speed=speed, bend=bend,
                strips=strips, fast=fast, single=single, turns=turns, coarse=coarse, length=length)


def angular_length(curve, axis, phase, count=PHASES):
    """Independent split at both edges of all translated strips."""
    require(axis in (0, 1) and 0 <= phase <= 1, 'angular bin')
    lines = []
    for offset in (phase, phase+1/count):
        start = int(np.floor((curve.center[axis]-curve.upper)/H-offset))
        end = int(np.ceil((curve.center[axis]+curve.upper)/H-offset))
        lines.extend(H*(np.arange(start, end+1)+offset))
    axes = [np.empty(0), np.empty(0)]
    axes[axis] = np.sort(lines)
    breaks = partitions(curve.knots, curve.edges(axes))
    mid = (breaks[:-1]+breaks[1:])/2
    inside = (curve.path(mid)[0][:, axis]/H-phase) % 1 < 1/count
    return fsum(np.diff(breaks)[inside])


def charges(spectrum, guard, original):
    """Use smooth interpolation and a ramp at each cell seam the bin can cross."""
    count = guard['count']
    require(len(original) == 3, 'three charges')
    amp = 2*abs(spectrum.modes)
    amp[..., 0] *= .5
    size = amp.sum(axis=-1)
    jumps = mode_data(size.shape[1]+2)['jump'][:, 2:]
    result = []
    for q, pairs in enumerate(PAIRS):
        old = original[q]
        jump = upper(fsum(size[j] @ jumps[i] for i, j in pairs)/len(pairs))
        seam = upper(F(jump)*F(guard['length'])/(4*count))
        smooth = old['assignment']
        between = upper(smooth+seam)
        total = upper(fsum((old['trapezoid'], old['assignment'], between)))
        result.append(dict(index=q, angular=guard['length'], jump=jump, seam=seam, smooth=smooth,
            trapezoid=old['trapezoid'], assignment=old['assignment'], between=between, total=total,
            previous=old['between'], previous_total=old['total']))
    return result


def interpolate(series, phase):
    """Return a phase chord, wrapping the last segment onto the first knot."""
    n = series.shape[-1]
    pos = n*(phase % 1.)
    left = int(pos)
    weight = pos-left
    return (1-weight)*series[..., left % n]+weight*series[..., (left+1) % n]


def phases_near_turns(curve, count=PHASES):
    """Both half bins containing the two turns of each coordinate, and the seam."""
    low, high = [], []
    for d, (a, b, _, _) in enumerate(curve.turns):
        values = curve.path(np.array([a, b]))[0][:, d]/H
        low.append((np.floor(values.min()*count)+.5) % count/count)
        high.append((np.floor(values.max()*count)+.5) % count/count)
    return (tuple(low), tuple(high), (1-.5/count, .5/count))
