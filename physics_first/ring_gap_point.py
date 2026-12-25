"""Point readings with the full-square inverse at the 9 mm release.

Distances are in mm, fluxes in mm²/s. Positive costs and signed interval
sums enclose exact sums of their binary64 inputs. Numerical sensitivities
of the field and transform remain separate from the analytic bounds.
"""
from fractions import Fraction as F
from functools import lru_cache

from . import ring_width_range as axis
from .ring_calibration import Interval
from .ring_gap_width import FULL, LABEL
from .ring_grid import TAU
from .ring_mixed import upper
from .ring_offsets import ANGLES, PHASES
from .ring_phase_chord import projection_guard
from .ring_radius import require
from .ring_reconstruct import norms
from .ring_width_modes import mode_data

POINT = F(0)       # Actual squared width ratio. Never use a full-width default.
ASSUMED = 1        # Endpoint on one axis. FULL is the product index for (1, 1).
TURN = F(upper(TAU))


def cost(*terms):
    """Outward sum of nonnegative charges, including under cancellation elsewhere."""
    require(terms and min(terms) >= 0, 'invalid cost')
    exact = sum(map(F, terms))
    result = upper(exact)
    require(F(result) >= exact, 'short cost')
    return result


def total(*positive, subtract=()):
    """Add intervals with specified subtractions. Do not cancel repeated inputs."""
    require(positive, 'empty interval sum')

    def difference(key, other):
        return (sum(F(getattr(v, key)) for v in positive)
                - sum(F(getattr(v, other)) for v in subtract))

    center = difference('value', 'value')
    low, high = difference('low', 'high'), difference('high', 'low')
    value = Interval.enclose(float(center), float(low), float(high))
    require(F(value.low) < low <= center <= high < F(value.high), 'short signed sum')
    return value


def strict_test(name, side, limit):
    """Check both asymmetric quarter tests. Equality never passes."""
    require(side in ('lower', 'upper'), 'signed error side')
    direction = 1 if side == 'lower' else -1
    m = 1+direction*F(limit.value)
    lo, hi = sorted(1+direction*F(x) for x in (limit.low, limit.high))
    minus, plus = 4*lo-3*m, 5*m-4*hi
    return dict(release=LABEL, scope=name, side=side, center=m, low=lo, high=hi,
                minus=minus, plus=plus, slack=float(min(minus, plus)),
                resolved=min(minus, plus) > 0)


def width_limits(point, square, rates):
    """Use a sign on the represented derivative, never on the spatial remainder."""
    d, e = rates
    require(d.sign == e.sign == 'positive' and
            all(4*F(v.low) > 3*F(v.value) and 5*F(v.value) > 4*F(v.high)
                for v in rates) and d.value <= e.value, 'unresolved width derivative')
    require(all(lo.value < hi.value for lo, hi in (point, square)), 'reversed endpoint limits')
    # The point lower and full upper limit already each contain the *one*
    # uniform spatial charge. Only the sign, not a transferred increment, is used.
    return point[0], square[1]


@lru_cache(4)
def products(n):
    """Exact tensors for the centered expansion using the stored shifts and radii."""
    data = mode_data(n, POINT)
    v = tuple((1, 0, -1, 0)[i % 4] for i in range(n))
    d, r, a = [tuple(map(F, data[key][ASSUMED])) for key in ('center', 'radius', 'amplitude')]
    factors = []
    for i in range(n):
        for j in range(n):
            delta = d[i]*v[j]+v[i]*d[j]+d[i]*d[j]
            factors.append((F(TAU)*delta, TURN*r[i]*r[j], TURN*a[i]*a[j]))
    return factors


def moment_bounds(patch, curve, expansion):
    """Contract signed means and RMS at true width zero and correction (1,1)."""
    length = upper(TAU*curve.speed_bounds()[0])
    weight = F(norms(1.)[0])
    require(weight >= F(17, 12), 'full inverse norm')
    spatial = upper(F(length)*(1+weight**2)*F(patch.remainder))
    constant = mixed = raw = F(0)
    factors = products(len(expansion.means))
    for (c, r, a), mean, rms in zip(factors, expansion.means.flat, expansion.rms.flat, strict=True):
        constant += c*F(mean)
        mixed += r*F(rms)
        raw += a*F(rms)
    center = float(constant)
    rounding = upper(abs(constant-F(center)))
    poly, original = upper(mixed), upper(raw)
    require(F(poly) >= mixed and F(original) >= raw, 'short interaction')
    return dict(length=length, velocity=patch.remainder, spatial=spatial,
                constant=center, rounding=rounding, mixed_poly=poly, raw_poly=original,
                mixed=cost(poly, spatial), uncentered=cost(original, spatial))


def harmonic_bounds(row):
    """Bound a real series and two angular derivatives by its complex coefficients."""
    value = first = second = F(0)
    for k, coefficient in enumerate(row):
        a = (1 if k == 0 else 2)*(F(abs(coefficient.real))+F(abs(coefficient.imag)))
        value += a
        first += k*a
        second += (k*k)*a
    return upper(value), upper(first), upper(second)


def charges(curve, spectrum, angles=ANGLES, phases=PHASES):
    """Rebuild the trapezoid, assignment and chord terms from the point modes.

    R371's geometry applies unchanged. Its jump table assumes actual full
    squares, so compute both derivative-jump terms directly here.
    """
    old = axis.charges(curve, spectrum, angles, phases, POINT)[FULL]
    guard = projection_guard(curve, phases)
    radius = F(guard['radius'])
    speed = upper(radius+F(guard['first']))
    acceleration = upper(radius+F(guard['second']))
    contacts = 2*(int(2*(radius+F(guard['offset'])))+1)
    data = spectrum.modes[ASSUMED]
    bounds = mode_data(len(data)+2, POINT)
    require(contacts >= old['contacts'], 'angular contacts')
    records = []
    for k, row in enumerate(data, 2):
        u, v, w = harmonic_bounds(row)
        r, b, c, j = (F(bounds[key][ASSUMED, k])
                      for key in ('radius', 'slope', 'curvature', 'jump'))
        variation = (F(w)*r+2*F(v)*b*F(speed)+F(u)*(c*F(speed)**2+b*F(acceleration)))
        records.append(dict(mode=k, size=u, first=v, second=w, smooth=upper(TURN*variation),
                            jump=upper(F(u)*j), curvature=upper(F(u)*c)))

    def accumulation(key):
        return cost(*(r[key] for r in records))

    smooth, jump, curvature = map(accumulation, ('smooth', 'jump', 'curvature'))
    contact = upper(contacts*F(speed)*F(jump))
    trapezoid = max(old['trapezoid'], upper(F(cost(smooth, contact))*(TURN/angles)**2/8))
    assignment = max(old['assignment'], upper(TURN*F(curvature)/(8*phases**2)))
    seam = upper(F(guard['length'])*F(jump)/(4*phases))
    between = cost(assignment, seam)
    result = dict(speed=speed, acceleration=acceleration, contacts=contacts,
                  length=guard['length'], smooth=smooth, jump=jump, contact=contact,
                  curvature=curvature, trapezoid=trapezoid, assignment=assignment,
                  seam=seam, between=between, total=cost(trapezoid, assignment, between),
                  nearest=old['between'], nearest_total=old['total'])
    return result, records


def interpolation_cost(row, phase):
    if (phase*PHASES).is_integer():
        return cost(row['trapezoid'], row['assignment'])
    return row['total']


def response(spectrum, angles=ANGLES, phases=PHASES, shifted=False):
    return axis.responses(spectrum, angles, phases, shifted, POINT)[FULL]
