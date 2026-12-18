"""R312. Leading stationary transport errors for transverse face means (SI).

d(component, *axes) gives a velocity derivative at a common point. Axis 0
means x and axis 1 means y, irrespective of the storage order of arrays.
"""
import numpy as np

from . import elliptic_circulation as local
from . import elliptic_face_rates as exact
from . import elliptic_reconstruction as loops
from . import elliptic_torque as ellipse


def coefficients(d, i, *, differentiate=None):
    """Coefficients of h² in numerical minus exact mean acceleration.

    Optionally differentiate each product before evaluation, for the curl.
    'long' is the change from λ=0 to λ=−1/6. 'curvature' and 'covariance'
    give the reduced two-interval expression independently of that split.
    """
    t = 1-i
    averaging = interpolation = short = long = curvature = covariance = 0
    for j in (0, 1):
        s = 1-j

        def product(a, b):
            if differentiate is None:
                return d(j, *a)*d(i, *b)
            return (d(j, *a, differentiate)*d(i, *b)
                    + d(j, *a)*d(i, *b, differentiate))

        cross = product((t,), (j, t))/12
        normal = product((i, i), (j,))
        averaging += (product((t, t), (j,))-product((s, s), (j,)))/24 + cross
        interpolation -= normal/8
        left = product((j, j), (j,))
        middle = product((j,), (j, j))
        right = product((), (j, j, j))
        short -= left/8 + middle/4 + right/6
        long += left/12 + middle/4 + right/6
        curvature -= normal/6
        covariance += cross
    one = averaging+interpolation+short
    return dict(averaging=averaging, interpolation=interpolation, short=short, long=long,
                curvature=curvature, covariance=covariance, R301=one, R302=one+long)


def curl_coefficients(d):
    """Coefficient of h² in the reconstructed transport error per area."""
    dx = coefficients(d, 1, differentiate=0)
    dy = coefficients(d, 0, differentiate=1)
    return {k: dx[k]-dy[k] for k in dx}


def velocity_derivatives(psi):
    """Use the same stream polynomial as R311 for all mixed derivatives."""
    def derivative(component, *axes):
        y = sum(axes)+1-component
        return (2*component-1)*psi[len(axes)+1-y, y]
    return derivative


def prediction(core, h, angle, dtype=np.float64):
    """Signed terms per true Γ at square centers, including an independent curl."""
    x, y = local.centers(core['j'], core['i'], dtype(h))
    H = exact.hessian(angle, dtype)
    p = loops.derivatives(x.astype(dtype), y.astype(dtype), H)
    terms = curl_coefficients(velocity_derivatives(p))
    # Third-derivative products cancel for u = (−ψ_y, ψ_x).
    terms['reduced'] = ((p[2, 0]-2*p[0, 2])*p[3, 1] + (2*p[2, 0]-p[0, 2])*p[1, 3]
                        + p[1, 1]*(p[0, 4]-p[4, 0]))/12
    scale = dtype(h)**4/core['gamma'].astype(dtype)
    return {k: scale*v for k, v in terms.items()}


def support(core, h, angle):
    """Bound all reconstructed stencils by a box of radius five spacings."""
    distance = loops.margin(core, 2*round(ellipse.HALF_SIDE/h))
    x, y = local.centers(core['j'], core['i'], h)
    xx, xy, yy = exact.hessian(angle)
    r = loops.MARGIN*h
    maximum = 0.
    for X in (x-r, x+r):
        for Y in (y-r, y+r):
            q = (xx*X**2 + 2*xy*X*Y + yy*Y**2)/2
            if not np.all(q < 1):
                raise ValueError('transport stencil outside smooth support')
            maximum = max(maximum, q.max())
    return dict(margin=distance, max_box_q=maximum)


def face_errors(core, h, angle, sampled, numerical, method):
    """Compare at each distinct face of the selected loops, without extra neighbors."""
    half = round(ellipse.HALF_SIDE/h)
    errors, predictions = [], []
    for i, (dx, dy) in enumerate(((0, 1), (1, 0))):
        used = np.zeros_like(sampled[i], dtype=bool)
        used[core['j'], core['i']] = True
        used[core['j']+dy, core['i']+dx] = True
        j, k = np.nonzero(used)
        x, y = (k-half+dy/2)*h, (j-half+dx/2)*h
        p = loops.derivatives(x, y, exact.hessian(angle))
        leading = coefficients(velocity_derivatives(p), i)
        errors.append(numerical[i][used]-sampled[i][used])
        predictions.append(h*h*leading[method])
    actual, lead = np.concatenate(errors), np.concatenate(predictions)
    if not np.isfinite(actual-lead).all():
        raise ValueError('missing face in transport comparison')
    return dict(actual=actual, predicted=lead, remainder=actual-lead)


def budget(core, sampled, grid, lead):
    """R311 at rest. Replace only the transport evolution error by its prediction."""
    data = exact.attribution(core | grid, dict(area=0, edge=0), sampled, 'transport', 'zero', 0)
    exact.closure(data)
    truth, measured = data['exact'], data['sampled']
    stress, transport = data['stress_evolution'], data['transport_evolution']
    return dict(truth=truth, measured=measured, measurement=data['total_measurement'],
                transport=transport, stress=stress, prediction=lead, remainder=transport-lead,
                grid=data['grid'], forecast=measured+stress+lead, leading_only=truth+lead,
                with_transport=measured+transport, with_stress=measured+stress,
                without_measurement=truth+transport+stress)
