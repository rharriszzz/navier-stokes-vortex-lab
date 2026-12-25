"""Independent polynomial, disk and angular checks for the point-reading bound."""
from fractions import Fraction as F

import numpy as np

from . import ring_phase_chord as chord, ring_width_bound as joint, ring_width_modes as modes
from .ring_average import SquareSource
from .ring_gap_point import ASSUMED, FULL, POINT, charges, interpolation_cost, moment_bounds, response
from .ring_grid import SHIFT, TrigRim, analytic, quadrature
from .ring_mean_modes import CELL, REACH, basis
from .ring_mixed import H, ORDER, derivative, rim_data
from .ring_mixed_check import cuts
from .ring_offsets import DIRECTIONS, PHASES
from .ring_phase import AxisCuts
from .ring_phase_chord_check import manufactured as circles
from .ring_radius import require, within
from .ring_radius_check import read
from .ring_reconstruct import reconstruction
from .ring_width_range import spectra
from .ring_width_range_check import POINTS


def quartic(t):
    """Point-data error on the centered fourth power, in cell units."""
    p = (1+t)*t*(1-t)*(2-t)
    return -p+(12*t*t-12*t-2)/24


def point_modes():
    """Match all exact point rows to the λ=0 edge of the R375 value polynomial."""
    bounds, exact, _ = modes.catalogue(POINT)
    prior = [r for r in read('r373/coefficients.csv') if (r['endpoint'], r['true_index']) == ('1', '0')]
    polynomials = modes.powers(POINT)[ASSUMED]
    rows = [r for r in bounds if r['endpoint'] == ASSUMED]
    coefficients = [r for r in exact if r['endpoint'] == ASSUMED]
    for k, (row, record, poly, old) in enumerate(zip(rows, coefficients, polynomials, prior, strict=True)):
        require(row['mode'] == k == record['mode'] == int(old['mode']), 'point order')
        nums = list(map(int, record['numerators'].split()))
        den = record['denominator']
        ideal = (1, 0, -1, 0)[k % 4]
        require(len(nums) == CELL+1 and nums[0] == nums[-1], 'point seam')
        for a, b in zip(nums, old['numerators'].split(), strict=True):
            require(F(a, den)+ideal == F(int(b), int(old['denominator'])), 'R373 value at zero')
        jump = F(CELL*(nums[1]-nums[0]-nums[-1]+nums[-2]), den)
        slopes = derivative(poly)
        require(jump == slopes[0]-sum(slopes) and abs(jump) <= F(row['jump']), 'point jump')
        rows[k] = dict(row, signed_jump=str(jump))

    t = np.linspace(0., 1., 513)
    actual = modes.values(t, ratio_squared=POINT)[ASSUMED]
    other = modes.direct(t, ratio_squared=POINT)[ASSUMED]
    data = modes.mode_data(ratio_squared=POINT)
    require(np.all(actual >= data['low'][ASSUMED]-1e-12) and
            np.all(actual <= data['high'][ASSUMED]+1e-12), 'point hull')
    fourth = 8*quartic(t)/float(REACH)**4+8/(12*float(REACH)**2)
    controls = dict(count=len(rows), positions=len(t),
        cubic=within(actual[:, :4]-[0., 0., -2/75, 0.], 1e-13, 'low point modes'),
        quartic=within(actual[:, 4]-fourth, 1e-13, 'point fourth mode'),
        inversion=within(actual-other, 1e-12, 'point moment inversion'))
    require(len(rows) == ORDER and modes.PAIRS[FULL] == ((ASSUMED, ASSUMED),), 'point endpoint')
    return rows, coefficients, controls


def quadratic_roundoff():
    """Distinguish loss of unity in the binary basis from a changed quadratic mode."""
    t = np.linspace(0., 1., 43)
    weights = basis(t, CELL)
    measured = modes.values(t, 7, POINT)[ASSUMED, :, 2]
    reference = F(-2, 75)
    target = float(reference)
    # The exact row is constant. Compute its product with the rounded basis
    # as a rational number, independent of the floating matrix product.
    losses = [(sum(map(F, row))-1)*reference for row in weights]
    residual = [float(F(v)-reference-loss) for v, loss in zip(measured, losses, strict=True)]
    raw = abs(measured-target)
    delta = within(residual, 3e-17, 'direct quadratic product')
    # None of the three cyclic correlations use the non-dyadic test mesh.
    knots = []
    for count in (PHASES//4, PHASES//2, PHASES):
        samples = modes.values(np.arange(count)/count, ratio_squared=POINT)[ASSUMED, :, 2]
        error = within(samples-target, 3e-17, 'quadratic phase grid')
        knots.append(dict(count=count, maximum=error))
    return dict(count=len(t), largest=float(raw.max()), affected=int(np.sum(raw >= 3e-17)),
                partition=float(max(map(abs, losses))), remaining=delta, knots=knots)


def disk_controls():
    """A displaced signed disk sees a constant cubic shift and varying fourth powers."""
    center = np.array([.061, -.017])
    cubic = SquareSource.sample(center, 10, lambda p: SHIFT+p**3+p[:, ::-1])
    fourth = SquareSource.sample(center, 10, lambda p: SHIFT+p**4)
    direction = np.array([1., -.4])

    def product(p):
        return SHIFT+np.prod(p**4, axis=1)[:, None]*direction

    mixed = SquareSource.sample(center, 10, product)
    d4 = modes.mode_data(ratio_squared=POINT)['center'][ASSUMED, 4]
    records, probes = [], []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        small = spectra(cubic, curve, ratio_squared=POINT)
        null = within([response(s, 8192, 1024) for s in small], 1e-11, 'cubic variation')
        big = spectra(fourth, curve, ratio_squared=POINT)
        grids = [response(s) for s in big]
        costs = [charges(curve, s)[0] for s in big]
        require(all(np.ptp(a) > .0001 for a in grids), 'trivial fourth variation')
        cache = AxisCuts()
        for phase in POINTS:
            theta, w = quadrature(cuts(curve, phase, cache), 12)
            xz, normal = rim_data(curve, theta)
            t = (xz/H-phase) % 1.
            for d, p in enumerate(phase):
                m4 = 8*quartic(t[:, d])/float(REACH)**4+8/(12*float(REACH)**2)
                expected = w @ (normal[:, d]*(m4-d4)*(H*float(REACH))**4/8)
                measured = chord.interpolate(grids[d], p)
                limit = interpolation_cost(costs[d], p)
                delta = within(measured-expected, limit, 'fourth axis integral')
                probes.append(dict(normal_y=sign, axis=DIRECTIONS[d], phase=p, expected=expected,
                                    estimate=measured, discrepancy=delta, limit=limit))
        phase = POINTS[0]
        theta, w = quadrature(cuts(curve, phase, cache), 12)
        xz, normal = rim_data(curve, theta)
        cube = joint.densities(cubic, curve, theta, phase, ratio_squared=POINT)[FULL]
        expected = -(H**2/4)*(xz*normal).sum(axis=1)
        cube_error = within(cube.sum(axis=1)-expected, 1e-10, 'constant cubic shift')
        require(abs(w @ expected) > .01, 'lost cubic mismatch')
        t = (xz/H-phase) % 1.
        result = xz**4-.5*H**2*xz**2+H**4*quartic(t)
        expected = (result.prod(axis=1)-np.prod(xz**4, axis=1))*(normal @ direction)
        a, b = [joint.densities(mixed, curve, theta, phase, alt, POINT)[FULL]
                for alt in (False, True)]
        discrepancy = within([a.sum(axis=1)-expected, b.sum(axis=1)-expected, a[:, 3]-b[:, 3]],
                             1e-9, 'point fourth product')
        alternate = within(a-b, 1e-9, 'independent fourth product')
        local = moment_bounds(mixed, curve, joint.moments(mixed, curve, 2048))
        interaction = w @ a[:, 3]
        require(abs(interaction) < local['mixed_poly'] and abs(w @ expected) > 1e-6,
                'mixed fourth power')
        records.append(dict(normal_y=sign, variation=null, cubic_error=cube_error,
            cubic=w @ cube.sum(axis=1), quartic=w @ expected, mixed=interaction,
            bound=local['mixed_poly'], discrepancy=discrepancy, alternate=alternate))
    return records, probes


def manufactured():
    rows, coefficients, modes_checked = point_modes()
    disk, axes = disk_controls()
    tests = dict(modes=modes_checked, roundoff=quadratic_roundoff(), disk=disk,
                 axes=axes, circles=circles(),
                 affine=analytic(reconstruction(1.)), geometry=[], direct=[], patches=[],
                 max_relative_level=0.)
    return rows, coefficients, tests
