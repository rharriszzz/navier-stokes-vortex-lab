"""Signed integrals as quadratics in the squared assumed width ratio.

All grid values are fixed. Lengths in mm, velocities in mm/s, integrals in mm²/s.
"""
from fractions import Fraction
from math import inf, nextafter

import numpy as np

from .ring_average import square_rule
from .ring_calibration import Interval
from .ring_cubic import CubicGrid, weights
from .ring_grid import SHIFT, TrigRim, partitions, quadrature
from .ring_mixed import H
from .ring_radius import require, within
from .ring_reconstruct import monomial_inverse

TERMS = ('net', 'circulation')
BASES = ('power', 'bernstein')


def axis_weights(t):
    """Return the constant and μ coefficients, with μ = (assumed width / h)²."""
    return weights(t), -np.column_stack((1-t, 3*t-2, 1-3*t, t))/24


def moment_weights(t):
    # The inverse moment map is affine because two second derivatives kill a
    # cubic. Get its slope by solving the two unit problems, without Lagrange.
    v = np.polynomial.polynomial.polyvander(t, 3)
    constant = monomial_inverse(0.)
    return v @ constant, v @ (monomial_inverse(1.)-constant)


def coefficients(grid, xz, independent=False, drift=False):
    """Compute all three vector coefficients on each 4 by 4 patch."""
    if independent:
        indices = [np.searchsorted(a, p, side='right')-1
                   for a, p in zip(grid.axes, xz.T, strict=True)]
        i, j = indices
        require(np.all((i >= 1) & (j >= 1) & (i+2 < len(grid.axes[0])) &
                       (j+2 < len(grid.axes[1]))), 'incomplete moment patch')
        (lx, dx), (lz, dz) = [moment_weights((p-a[k])/(a[k+1]-a[k]))
                              for p, a, k in zip(xz.T, grid.axes, indices, strict=True)]
    else:
        uv = grid.index(xz)
        cell = np.floor(uv).astype(int)
        require((cell >= 1).all() and (cell+2 < grid.u.shape[:2]).all(), 'incomplete patch')
        i, j = cell.T
        (lx, dx), (lz, dz) = map(axis_weights, (uv-cell).T)
    k = np.arange(-1, 3)
    block = grid.u[i[:, None, None]+k[:, None], j[:, None, None]+k]
    if drift:
        block = block+SHIFT

    def tensor(x, z):
        return np.einsum('ni,nj,nijc->nc', x, z, block)

    return np.stack((tensor(lx, lz), tensor(dx, lz)+tensor(lx, dz), tensor(dx, dz)))


def bernstein(power):
    """Convert uncharged, signed coefficients before comparing numerical settings."""
    a, b, c = power
    return np.stack((a, a+b/2, a+b+c))


def integrate(rim, grid, edges, order=12, independent=False, verify=None):
    """Signed integrals need cell boundaries but no moving zeros of normal velocity."""
    cuts = partitions(rim.knots, edges)
    theta, w = quadrature(cuts, order)
    xz, dl = rim.path(theta)
    mid = rim.path((cuts[1:]+cuts[:-1])/2)[0]
    local = grid.index(xz)-np.repeat(np.floor(grid.index(mid)), order, axis=0)
    require(local.min() >= -1e-10 and local.max() <= 1+1e-10, 'missed cell crossing')
    normal = dl[:, ::-1]*[-rim.sign, rim.sign]
    area = .5*np.einsum('n,nc,nc', w, xz-rim.center, normal)
    if verify:
        verify(xz, area)

    def measure(drift):
        u = coefficients(grid, xz, independent, drift)
        power = np.stack([np.einsum('n,knc,nc->k', w, u, v) for v in (normal, dl)], axis=1)
        return np.stack((power, bernstein(power)))

    values = measure(False)
    require(np.isfinite(values).all(), 'nonfinite integral')
    shift = abs(measure(True)-values)
    within(shift, 1e-8, 'coefficient drift')
    return values, shift, area


def manufactured():
    """The x³z² field has a nonzero quadratic signal in both signed integrals."""
    center = np.array([2.117, -.386])
    radius = 1.24

    def field(p):
        x, z = (p-center).T
        return SHIFT+(x**3*z**2)[:, None]*np.ones(2)

    grid = CubicGrid.sample(center, radius, (H, 0., .5),
                            lambda x: square_rule(x, H, 4, field))
    s = H**2/24
    expected = np.pi*radius**2*np.array([radius**4/8+3*radius**2*s+12*s*s,
                                         -3*radius**2*s-24*s*s, 12*s*s])
    rows = []
    for sign in (1, -1):
        rim = TrigRim(center, sign, np.full(64, radius))
        target = expected[:, None]*[1, -sign]
        for alt in (False, True):
            actual, shift, _ = integrate(rim, grid, rim.edges(grid.axes), independent=alt)
            error = within(actual-[target, bernstein(target)], 1e-9, 'disk coefficients')
            rows.append(dict(normal_y=sign, independent=alt, powers=target.tolist(),
                             discrepancy=error, drift=float(shift.max())))
    return rows


def exact_value(values, mu):
    """Evaluate Bernstein coefficients by de Casteljau in rational arithmetic."""
    require(0 <= mu <= 1, 'squared width ratio')
    a, b, c = map(Fraction, values)
    t = Fraction(mu)
    return (1-t)*((1-t)*a+t*b)+t*((1-t)*b+t*c)


def evaluate(controls, width):
    require(0 <= width <= H, 'assumed width')
    mu = (Fraction(width)/Fraction(H))**2
    value, lo, hi = [exact_value([getattr(c, k) for c in controls], mu)
                     for k in ('value', 'low', 'high')]
    return Interval.enclose(float(value), float(lo), float(hi))


def isolate(values):
    """Bracket one strictly increasing crossing in width, preserving strict signs."""
    a, b, c = map(Fraction, values)
    require(a < b < c and a < 0 < c, 'expected a unique crossing')
    lo, hi = Fraction(0), Fraction(H)
    for _ in range(44):
        mid = (lo+hi)/2
        test = exact_value((a, b, c), (mid/Fraction(H))**2)
        if test == 0:
            return nextafter(float(mid), -inf), nextafter(float(mid), inf)
        if test < 0:
            lo = mid
        else:
            hi = mid
    return float(lo), float(hi)


def boundaries(percentages, margins):
    """All five quadratic inequalities use exact binary64 control values.

    Margin m is positive for a nominal pass. The strict test requires both
    m−4δ choices positive to pass or both m+4δ choices negative to miss.
    """
    require(len(margins) == len(percentages) == 3, 'quadratic controls')
    require(all(p.sign == 'positive' for p in percentages), 'absolute value branch')
    for left, right in zip(percentages, percentages[1:]):
        require((right-left).sign == 'negative', 'unresolved monotonicity')
    tests = {'central': []}
    for p, m in zip(percentages, margins, strict=True):
        require(Interval(1., 1., 1.)-abs(p) == m, 'changed margin')
        center = Fraction(m.value)
        tests['central'].append(center)
        for side, dev in [('low', center-Fraction(m.low)), ('high', Fraction(m.high)-center)]:
            tests.setdefault('miss_'+side, []).append(center+4*dev)
            tests.setdefault('pass_'+side, []).append(center-4*dev)
    rows = []
    for name, values in tests.items():
        lo, hi = isolate(values)
        rows.append(dict(test=name, lower_mm=lo, upper_mm=hi,
                         **{f'control_{i}': str(x) for i, x in enumerate(values)}))
    # First failing miss inequality ends a miss. Last passing inequality starts a pass.
    for name, op in (('miss', min), ('pass', max)):
        pair = [r for r in rows if r['test'].startswith(name+'_')]
        selected = op(pair, key=lambda r: r['lower_mm'])
        require(selected['upper_mm'] == op(r['upper_mm'] for r in pair), 'crossing order')
        selected['boundary'] = name
    for r in rows:
        r.setdefault('boundary', 'central' if r['test'] == 'central' else '')
    return rows
