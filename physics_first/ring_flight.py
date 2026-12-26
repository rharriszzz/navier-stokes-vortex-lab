"""R390. Leading translation sensitivity of a circular section of a curved tube.

Axisymmetric incompressibility gives div_plane u = −u_r/r. On a circular
rim replace r by the tube-center radius R. With positive local circulation
C the integrated derivative of outward flow is −C/(2R) along flight.
All lengths in mm except the integer displacements, which are in µm.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt

from .ring_direction import down
from .ring_loop import strict_sign
from .ring_mixed import upper
from .ring_radius import require

RADIUS = F(15)
CIRCULATION = F(1800)
SPEED = CIRCULATION/(2*RADIUS)
MODELS = ('direct', 'paired', 'separate')


def sqrt3(digits=24):
    require(isinstance(digits, int) and digits > 0, 'invalid precision')
    scale = 10**digits
    n = isqrt(3*scale**2)
    lo, hi = F(n, scale), F(n+1, scale)
    require(lo*lo < 3 < hi*hi, 'lost radical enclosure')
    return lo, hi


ROOT = sqrt3()


@dataclass(frozen=True)
class Prediction:
    """Exact value a + b√3 in mm²/s and rational evaluation bounds."""
    a: F
    b: F

    def __neg__(self):
        return Prediction(-self.a, -self.b)

    def __sub__(self, other):
        return Prediction(self.a-other.a, self.b-other.b)

    @property
    def bounds(self):
        first, second = (self.a+self.b*z for z in ROOT)
        return min(first, second), max(first, second)

    @property
    def value(self):
        return sum(self.bounds)/2

    @property
    def sign(self):
        if not (self.a or self.b):
            return 'zero'
        low, high = self.bounds
        require(low > 0 or high < 0, 'unresolved prediction')
        return 'positive' if low > 0 else 'negative'


def prediction(dx: int, dz: int, net=False):
    """Use relative facing−far displacement for X, one lab displacement for net."""
    require(type(dx) is int and type(dz) is int, 'integer µm required')
    multiplier = (-SPEED if net else SPEED)/2000
    return Prediction(dx*multiplier, dz*multiplier)


@dataclass(frozen=True)
class Observation:
    value: F
    direct: F
    paired: F
    separate: F

    def __post_init__(self):
        require(min(self.costs) >= 0 and (min(self.costs) > 0 or
                self.value == max(self.costs) == 0), 'missing section costs')

    @property
    def costs(self):
        return self.direct, self.paired, self.separate

    def reverse(self):
        return Observation(-self.value, *self.costs)

    def minus(self, other):
        """The two sections contribute absolute costs even for cancellation."""
        return Observation(self.value-other.value,
                           *(x+y for x, y in zip(self.costs, other.costs, strict=True)))


def assess(p: Prediction, obs: Observation):
    """Compare a physical approximation with an enclosed measured change.

    The error here encloses numerical uncertainty, not omitted physics.
    The small evaluation allowance covers the radical in the prediction.
    """
    low, high = p.bounds
    center = (low+high)/2
    eval_error = (high-low)/2
    residual = obs.value-center
    require(obs.direct > 0 or (p.sign == 'zero' and not obs.value), 'inconsistent identity')
    record = dict(observed=obs.value, a=p.a, b=p.b, predicted=float(center),
                  model_sign=p.sign, residual=float(residual), root_cost=upper(eval_error))
    for k, charge in zip(MODELS, obs.costs, strict=True):
        record[k] = charge
        record[k+'_sign'] = strict_sign(obs.value, charge, not charge)['sign']
        record[k+'_residual'] = strict_sign(residual, charge+eval_error, not charge)['sign']
    for key in ('_sign', '_residual'):
        require(not {'positive', 'negative'} <= {record[k+key] for k in MODELS},
                'contradictory charges')
    e = 4*(obs.direct+eval_error)
    record.update(low_abs=max(0., down(abs(residual)-e)), high_abs=upper(abs(residual)+e))
    ratio = low_ratio = high_ratio = None
    if p.sign != 'zero':
        ratio = float(obs.value/center)
        corners = [(obs.value+u*obs.direct)/z for z in (low, high) for u in (-4, 4)]
        low_ratio, high_ratio = down(min(corners)), upper(max(corners))
        require(low_ratio <= ratio <= high_ratio, 'ratio bounds')
    return dict(**record, ratio=ratio, low_ratio=low_ratio, high_ratio=high_ratio)
