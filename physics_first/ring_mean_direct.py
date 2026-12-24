"""Physical square quadrature and the frozen independent tests of the width envelope."""
from dataclasses import dataclass
from math import factorial, pi

import numpy as np

from .ring_average import square_rule
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import GAPS, TAU, planar_velocity
from .ring_mixed import FLOOR, H, ORDER, upper
from .ring_offsets import DIRECTIONS, PHASES
from .ring_radius import require, within
from .ring_reconstruct import norms, reconstruction, repeat_index
from .ring_reconstruct_check import digest
from .ring_strain import RADIUS

EXTREMES = dict(zip(GAPS, (((17144, 31758), (956, 15608)), ((17113, 32023), (839, 15849)),
                           ((17082, 32254), (752, 16020))), strict=True))


@dataclass(frozen=True)
class Reading:
    name: str
    ratio: float
    knots: tuple

    @property
    def phase(self):
        return tuple(k/PHASES for k in self.knots)

    @property
    def width(self):
        return H*self.ratio

    def meta(self):
        x, z = self.phase
        return dict(case=self.name, width_mm=self.width, h_mm=H, phase_x=x, phase_z=z)


def readings(label, sectors):
    pair = EXTREMES[label]
    result = []
    for case, key, op, expected in zip(('lower', 'upper'), ('max', 'min'), (max, min), pair,
                                       strict=True):
        coordinates = []
        for axis in DIRECTIONS:
            rows = [r for r in sectors if r['release'] == label and r['axis'] == axis and
                    int(r['width_index']) == 16]
            require(len(rows) == 64, 'sector count')
            chosen = op(rows, key=lambda r: float(r[key+'imum']))
            coordinates.append(int(chosen['arg'+key]))
        require(tuple(coordinates) == expected, 'frozen prediction')
        result.append(Reading(case, 1., expected))
    return (*result, Reading('narrow', 3/8, (10001.5, 26431.25)),
            Reading('wide', 15/16, (31937.75, 16955.5)))


def mean_remainder(case, width, order):
    """Taylor bound on the norm of tensor Gauss error for Gaussian line velocities."""
    require(0 <= width <= H and isinstance(order, int) and order > 0, 'invalid mean rule')
    n = 2*order
    core = 1000*case.core
    length = 4*pi*1000*RADIUS
    derivative = ((case.gamma*1e6)*length*(2/core)**(n+2)*factorial(order)/(4*pi**2*(n+1)))
    return upper(4*derivative*(width/2)**n/factorial(n)*(1+1e-13))


def grids_for(o, source, sample):
    kind = reconstruction(sample.ratio)
    spec = (H, *sample.phase)
    def actual(xz, lab, order):
        return square_rule(xz, sample.width, order, lambda x: planar_velocity(lab, x))
    grids = {n: kind.sample(o.center, o.extent, spec, lambda x: actual(x, lab, 8))
             for n, lab in o.labs.items()}
    grid = grids[FINE.source]
    points = np.stack(np.meshgrid(*grid.axes, indexing='ij'), axis=-1).reshape(-1, 2)
    data = grid.u.reshape(-1, 2)
    lab = o.labs[FINE.source]
    def diff(values):
        return np.linalg.norm(data-values, axis=1).max()
    coarse = diff(actual(points, lab, 4))
    errors = dict(refinement=diff(actual(points, lab, 6)),
                  primitive=diff(source.average(sample.width, True).evaluate(points)),
                  projected=diff(source.average(sample.width).evaluate(points)))
    within(list(errors.values()), 1e-8, 'node comparison')
    rim = o.curves['peak', 'fine']
    reindexed = repeat_index(grid, sample.phase, rim.path(np.arange(128)*TAU/128)[0])
    length = TAU*max(o.curves[name, 'fine'].speed_bounds()[0] for name in ORIGINS)
    bound = mean_remainder(lab.release, sample.width, 8)
    a, b = norms(sample.ratio)
    numerical = upper(length*a*a*sum(errors.values()))
    tail = upper(length*a*a*bound)
    charge = upper(numerical+tail)
    require(charge < FLOOR, 'direct node budget')
    hashes = {'digest_'+str(n): digest(g) for n, g in grids.items()}
    return grids, dict(nodes=len(data), order=8, source_order=ORDER, coarse=coarse, **errors,
                       reindexed=reindexed, length=length, weight=a, derivative=b, remainder=bound,
                       numerical=numerical, tail=tail, allowance=charge, **hashes)
