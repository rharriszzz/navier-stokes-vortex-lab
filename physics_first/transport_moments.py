"""Independent R312 controls for staggered transfer. Dimensionless variables."""
from fractions import Fraction as F
from math import factorial, log2

import numpy as np

from . import elliptic_transport as op
from . import flux_work
from .disk_circulation import Edges
from .pressure_circulation import reconstructed

WEIGHTS = (('R301', F(0)), ('R302', flux_work.TWO_INTERVAL))
RADIUS = 5
SIZES = (64, 128, 256)
ORDER_MIN = 3.7
RELATIVE_MAX = .07


def polynomial_acceleration(velocity, i):
    """Multiply monomials for −(u · ∇)u_i without using face samples."""
    result = {}
    for j in (0, 1):
        for a, v in velocity[j].items():
            for b, u in velocity[i].items():
                if b[j]:
                    key = a[0]+b[0]-(j == 0), a[1]+b[1]-(j == 1)
                    result[key] = result.get(key, 0)-u*v*b[j]
    return result


def polynomial_mean(p, i, x, y, h):
    """Exact transverse integral of a polynomial about each face center."""
    along, across = (x, y) if i == 0 else (y, x)
    powers = {}
    result = 0
    for key, value in p.items():
        n = key[1-i]+1
        if n not in powers:
            powers[n] = ((across+h/2)**n-(across-h/2)**n)/(n*h)
        result += value*along**key[i]*powers[n]
    return result


def center(e, h, location):
    if location < 2:
        return e[location][RADIUS, RADIUS]
    finite = Edges(e.x[:, :-1], e.y[:-1, :])
    return reconstructed(finite, h)[RADIUS-1, RADIUS-1]


def polynomial_checks():
    """Extract the h² coefficient exactly on mixed quartics with density change."""
    rows = []
    for seed in (3, 7, 13):
        rng = np.random.default_rng(seed)
        velocity = [{(a, b): F(int(rng.integers(-4, 5)))
                     for a in range(5) for b in range(5-a)} for _ in range(2)]
        acceleration = [polynomial_acceleration(velocity, i) for i in (0, 1)]

        def d(component, *axes):
            a, b = axes.count(0), axes.count(1)
            return factorial(a)*factorial(b)*velocity[component][a, b]

        for location in range(3):
            predicted = op.coefficients(d, location) if location < 2 else op.curl_coefficients(d)
            if predicted['R302'] != predicted['curvature']+predicted['covariance']:
                raise ValueError('polynomial reduction failed')
            errors = {k: [] for k, _ in WEIGHTS}
            density = []
            for h in map(F, (1, 2, 3)):
                # Centers of cells relative to the test face or curl point.
                line = np.arange(-RADIUS, RADIUS+1)*h
                x, y = np.meshgrid(line-(location != 1)*h/2, line-(location != 0)*h/2)

                def transverse(poly):
                    return Edges(polynomial_mean(poly[0], 0, x+h/2, y, h),
                                 polynomial_mean(poly[1], 1, x, y+h/2, h))

                e, true = transverse(velocity), center(transverse(acceleration), h, location)
                for method, weight in WEIGHTS:
                    state = flux_work.rates(e, F(3), h, weight=weight)
                    density.append(state.density[RADIUS, RADIUS])
                    errors[method].append(center(state.acceleration, h, location)-true)
            if not any(density):
                raise ValueError('density control degenerate')
            row = dict(seed=seed, quantity=('x', 'y', 'curl')[location])
            for method, (a, b, c) in errors.items():
                # D(h)/h² has degree at most two in h². Evaluate at zero.
                coefficient = 3*a/2 - 3*b/20 + c/90
                if not isinstance(coefficient, F) or coefficient != predicted[method]:
                    raise ValueError(f'polynomial coefficient failed at {row}, {method}')
                row[method] = str(coefficient)
            rows.append(row)
    return rows


# ψ = Σ amplitude cos(k · x + phase) on [0, 2π)², two nonparallel waves.
WAVES = (((2, 1), 1., .37), ((-1, 3), .35, -.61))


def wave_derivatives(x, y):
    """Differentiate the two trigonometric modes at fixed coordinates."""
    def d(component, *axes):
        result = 0.
        for (a, b), amplitude, phase in WAVES:
            speed = amplitude*(b, -a)[component]
            factor = a**axes.count(0)*b**axes.count(1)
            result += speed*factor*np.sin(a*x+b*y+phase+len(axes)*np.pi/2)
        return result
    return d


def wave_means(x, y, h, i):
    """Analytic means of sine and sine times cosine via sum and difference modes."""
    velocity = acceleration = 0.
    for k, amplitude, phase in WAVES:
        theta = k[0]*x+k[1]*y+phase
        vector = amplitude*np.array([k[1], -k[0]])
        velocity += vector[i]*np.sin(theta)*np.sinc(k[1-i]*h/(2*np.pi))
        for ell, scale, shift in WAVES:
            angle = ell[0]*x+ell[1]*y+shift
            factor = vector @ ell * scale * (ell[1], -ell[0])[i]
            for sign in (-1, 1):
                freq = k[1-i]+sign*ell[1-i]
                acceleration -= factor*np.sin(theta+sign*angle)*np.sinc(freq*h/(2*np.pi))/2
    return velocity, acceleration


def wave_checks():
    """Check the signed residual, including the reconstructed curl at its own phase."""
    rows, previous = [], {}
    for n in SIZES:
        h = 2*np.pi/n
        x, y = np.meshgrid(np.arange(n)*h, np.arange(n)*h)
        means, leads = [], []
        for i, (a, b) in enumerate(((x+h/2, y), (x, y+h/2))):
            means.append(wave_means(a, b, h, i))
            leads.append(op.coefficients(wave_derivatives(a, b), i))
        velocity, true = (Edges(*values) for values in zip(*means))
        interior = np.s_[RADIUS:-RADIUS, RADIUS:-RADIUS]
        leads.append(op.curl_coefficients(wave_derivatives(x[interior]+h/2, y[interior]+h/2)))
        for method, weight in WEIGHTS:
            state = flux_work.rates(velocity, 1., h, weight=weight)
            divergence = np.max(abs(state.density))
            if not divergence < 64*n*np.finfo(float).eps:
                raise ValueError('wave divergence')
            ex, ey = (a-b for a, b in zip(state.acceleration, true))
            curl = reconstructed(Edges(ex[:, :-1], ey[:-1, :]), h)
            observed = (ex, ey, curl[RADIUS-1:-RADIUS+2, RADIUS-1:-RADIUS+2])
            for key, value, pred in zip(('x', 'y', 'curl'), observed, leads):
                lead = h*h*pred[method]
                remainder = value-lead
                row = dict(method=method, n=n, quantity=key, divergence=divergence)
                for name, norm in (('rms', lambda z: np.sqrt(np.mean(z*z))),
                                   ('max', lambda z: np.max(abs(z)))):
                    row[name] = norm(remainder)
                    row[name+'_relative'] = row[name]/norm(lead)
                    if n != SIZES[0]:
                        row[name+'_order'] = log2(previous[method, key][name]/row[name])
                        if not row[name+'_order'] > ORDER_MIN:
                            raise ValueError(f'wave refinement failed {row}')
                    if n == SIZES[-1] and not row[name+'_relative'] < RELATIVE_MAX:
                        raise ValueError(f'wave residual failed {row}')
                previous[method, key] = row
                rows.append(row)
    return rows
