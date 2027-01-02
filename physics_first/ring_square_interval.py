"""R439. Directed enclosures for the recovered finite Fourier curves, in mm.

All decisions below are on integers or rationals. The floating-point edge
finder supplies candidates, never certification. No claim on the error in
the original physical model or in the calibration follows from this code.
"""
from fractions import Fraction as F
from math import ceil, comb, factorial, isqrt

from .ring_radius import require


UNIT = 1 << 128
HALF_WIDTH = F(1, 4)
GAP = F(1, 1 << 38)  # Half width of a bracket around a candidate cut, in rad.
PANELS = 4096
KEEP = 16            # All higher harmonics are bounded, not set to zero.
CHORDS = 64          # Bound each coordinate between consecutive vertices.


class Box:
    """Closed intervals with endpoints in multiples of 2⁻¹²⁸."""

    __slots__ = ('lo', 'hi')

    def __init__(self, lo, hi):
        if lo > hi:
            raise ValueError('inverted bounds')
        self.lo, self.hi = lo, hi

    @classmethod
    def span(cls, lo, hi):
        a, b = F(lo)*UNIT, F(hi)*UNIT
        if a > b:
            raise ValueError('inverted bounds')
        return cls(a.numerator//a.denominator, ceil(b))

    @classmethod
    def point(cls, x):
        return cls.span(x, x)

    def ends(self):
        return F(self.lo, UNIT), F(self.hi, UNIT)

    def __neg__(self):
        return Box(-self.hi, -self.lo)

    def __add__(self, b):
        return Box(self.lo+b.lo, self.hi+b.hi)

    def __sub__(self, b):
        return Box(self.lo-b.hi, self.hi-b.lo)

    def __mul__(self, b):
        a, c, d, e = self.lo, self.hi, b.lo, b.hi
        p = a*d, a*e, c*d, c*e
        return Box(min(p)//UNIT, -(-max(p)//UNIT))

    def times(self, n: int):
        return Box(n*self.lo, n*self.hi) if n >= 0 else Box(n*self.hi, n*self.lo)

    def over(self, n: int):
        if n <= 0:
            raise ValueError('expected positive divisor')
        return Box(self.lo//n, -(-self.hi//n))

    def square(self):
        a, b = self.lo**2, self.hi**2
        lower = 0 if self.lo <= 0 <= self.hi else min(a, b)
        return Box(lower//UNIT, -(-max(a, b)//UNIT))

    def sqrt(self):
        if self.lo < 0:
            raise ValueError('negative radicand')
        return Box(isqrt(self.lo*UNIT), 0 if not self.hi else 1+isqrt(self.hi*UNIT-1))

    def widen(self, radius):
        if radius < 0:
            raise ValueError('negative radius')
        error = ceil(F(radius)*UNIT)
        return Box(self.lo-error, self.hi+error)


def _atan_inverse(k):
    """An even number of terms gives the lower bound for arctan(1/k)."""
    lo = sum(F((-1)**i, (2*i+1)*k**(2*i+1)) for i in range(32))
    return Box.span(lo, lo+F(1, 65*k**65))


ZERO, ONE = Box.point(0), Box.point(1)
PI = _atan_inverse(5).times(16)-_atan_inverse(239).times(4)
PERIOD = PI.times(2)
QUARTER = PI.over(2)
K = PI.times(4)  # Wave number 2π/(0.5 mm).
INV_K = Box.span(F(UNIT, K.hi), F(UNIT, K.lo))
VARIANCE = ONE.over(24)  # w²/6 at w = 0.5 mm.
REMAINDER = F(1, factorial(33))


def sincos(x):
    """Reduce to |t| ≤ 1, then Taylor through degrees 33 and 32."""
    n = (x.lo+x.hi+QUARTER.lo)//(2*QUARTER.lo)
    t = x-QUARTER.times(n)
    require(-UNIT <= t.lo <= t.hi <= UNIT, 'trigonometric reduction')
    m = -t.square()
    a = b = ONE
    for i in range(32, 0, -2):
        a = ONE+(m*a).over(i*(i+1))
        b = ONE+(m*b).over(i*(i-1))
    s, c = (t*a).widen(REMAINDER), b.widen(REMAINDER)
    return ((s, c), (c, -s), (-s, -c), (-c, s))[n % 4]


def _norm_bounds(p, low, high):
    """Derivatives of ||p|| by differentiating its square, with ||p|| ≥ low."""
    d = [high]
    for j in range(1, 5):
        cross = sum(comb(j, i)*(p[i]*p[j-i]+d[i]*d[j-i]) for i in range(1, j))
        d.append(p[j]+cross/(2*low))
    return d


def _product4(a, b):
    return sum(comb(4, i)*a[i]*b[4-i] for i in range(5))


def bounds(coefficients):
    """Uniform derivative bounds for p, speed, and both integrands.

    For j > 0, p[j] bounds the norm of the j-th derivative of the position.
    r[j] bounds |R^(j)|, with r[0] bounding |R|. The same units are used
    for radian derivatives. All stored Fourier coefficients are included.
    """
    mass = [abs(F(float(c.real)))+abs(F(float(c.imag))) for c in coefficients]
    require(coefficients[0].real > 0 and coefficients[0].imag == 0, 'constant mode')
    r = [sum(a*k**j for k, a in enumerate(mass)) for j in range(4)]
    p = [sum(a*(k+1)**j for k, a in enumerate(mass)) for j in range(6)]
    lower = mass[0]-sum(mass[1:])
    require(lower > r[2] and lower > F(3, 2), 'strict convexity or size')
    # R^2 + 2R'^2 - R R'' > 0 and ||p'|| ≥ R.
    speed = _norm_bounds(p[1:], lower, p[1])
    # On an arc in a measured square 1/5 < d ≤ 1/sqrt(6) < 41/100 mm.
    distance = _norm_bounds(p, F(1, 5), F(41, 100))
    # Derivatives of exp(i k X) or exp(i k Z), using k < 13.
    complex_bound = [F(1)]
    for j in range(1, 5):
        complex_bound.append(13*sum(comb(j-1, i)*p[i+1]*complex_bound[j-1-i]
                                    for i in range(j)))
    # sqrt(2)/k < 1/8 for the two components together.
    wave = [b/8 for b in complex_bound]
    return dict(lower=lower, p=p, r=r, speed=speed,
                tail=sum(mass[KEEP+1:]),
                tail_derivative=sum(i*a for i, a in enumerate(mass) if i > KEEP),
                envelope4=_product4(distance, speed), wave4=_product4(wave, p[1:]),
                envelope0=distance[0]*speed[0], wave0=wave[0]*p[1])


class Fourier:
    """An enclosure of the exact real curve given by the binary64 inputs."""

    def __init__(self, rim, peak):
        require(rim.sign in (-1, 1), 'invalid traversal')
        self.sign = int(rim.sign)
        self.bound = bounds(rim.c)
        self.center = tuple(Box.point(float(c)) for c in rim.center)
        self.peak = tuple(Box.point(float(x)) for x in peak)
        self.modes = [(Box.point(float(c.real)), Box.point(float(c.imag)))
                      for c in rim.c[:KEEP+1]]

    def path(self, theta):
        st, ct = sincos(theta)
        r, dr = self.modes[0][0], ZERO
        s, c = st, ct
        for i, (a, b) in enumerate(self.modes[1:], 1):
            r = r+(c*a-s*b)
            dr = dr-(s*a+c*b).times(i)
            s, c = s*ct+c*st, c*ct-s*st
        r = r.widen(self.bound['tail'])
        dr = dr.widen(self.bound['tail_derivative'])
        x = self.center[0]+r*ct
        z = self.center[1]-(r*st).times(self.sign)
        return (x, z), (dr*ct-r*st, -(dr*st+r*ct).times(self.sign))

    def integrands(self, theta, center):
        (x, z), (dx, dz) = self.path(theta)
        d = ((x-center[0]).square()+(z-center[1]).square()+VARIANCE).sqrt()
        speed = (dx.square()+dz.square()).sqrt()
        u = sincos(K*(x-self.peak[0]))[0]
        v = sincos(K*(z-self.peak[1]))[0]
        return speed, d*speed, ((v*dx-u*dz)*INV_K).times(self.sign)


def _location(y, centers):
    labels = [i for i, c in enumerate(centers)
              if c-HALF_WIDTH < y.ends()[0] <= y.ends()[1] < c+HALF_WIDTH]
    require(len(labels) == 1, 'ambiguous or unsupported square')
    return labels[0]


def coordinate_ranges(curve):
    """A radial bound alone may include levels that miss the curve completely."""
    vertices = [curve.path(PERIOD.times(j).over(CHORDS))[0] for j in range(CHORDS)]
    # Linear interpolation on each chord, including the last one back to θ = 0.
    error = curve.bound['p'][2]*(PERIOD.ends()[1]/CHORDS)**2/8
    return tuple(Box(min(v.lo for v in row), max(v.hi for v in row)).widen(error).ends()
                 for row in zip(*vertices, strict=True))


def split(curve, axes, proposals):
    """Prove the midline list is exhaustive. Fail closed on a tangency or tie."""
    grid = tuple(tuple(F(float(c)) for c in axis) for axis in axes)
    require(len(grid) == 2, 'expected two axes')
    levels = {}
    ranges = coordinate_ranges(curve)
    for j, (row, (low, high)) in enumerate(zip(grid, ranges, strict=True)):
        require(len(row) >= 2 and all(b-a == 2*HALF_WIDTH for a, b in zip(row, row[1:])),
                'incomplete patch')
        require(row[0]-HALF_WIDTH < low < high < row[-1]+HALF_WIDTH, 'patch boundary')
        levels.update({(j, c+HALF_WIDTH): 0 for c in row[:-1] if low <= c+HALF_WIDTH <= high})

    ends = [(ZERO, ZERO)]
    hits = []
    for t in proposals:
        a, b = Box.point(F(float(t))-GAP), Box.point(F(float(t))+GAP)
        require(ends[-1][1].hi < a.lo and b.hi < PERIOD.lo, 'overlapping edge brackets')
        before, after = curve.path(a)[0], curve.path(b)[0]
        crossed = []
        for j, edge in levels:
            l, r = before[j].ends(), after[j].ends()
            if l[1] < edge < r[0] or r[1] < edge < l[0]:
                crossed.append((j, edge))
        require(len(crossed) == 1, 'crossing bracket')
        hit = crossed[0]
        levels[hit] += 1
        hits.append(hit)
        ends.append((a, b))
    # Every possible interior line has two bracketed intersections. Strict
    # convexity gives at most two, including roots right at the period seam.
    require(all(n == 2 for n in levels.values()), 'missing nearest-center change')
    ends.append((PERIOD, PERIOD))
    arcs = []
    for left, right in zip(ends, ends[1:]):
        a, b = left[1], right[0]
        xy = curve.path((a+b).over(2))[0]
        pair = tuple(_location(y, row) for y, row in zip(xy, grid, strict=True))
        arcs.append((a, b, pair))
    require(arcs[0][-1] == arcs[-1][-1], 'open support at seam')
    for (_, _, ij), (_, _, kl), (axis, level) in zip(arcs[:-1], arcs[1:], hits, strict=True):
        require(abs(ij[axis]-kl[axis]) == 1 and ij[1-axis] == kl[1-axis] and
                (grid[axis][ij[axis]]+grid[axis][kl[axis]])/2 == level,
                'nonadjacent nearest centers')
    return grid, hits, arcs, ranges


NAMES = ('length', 'envelope', 'wave')


def enclose(rim, peak, axes, proposals):
    """Composite Simpson panels inside each cell. Charge all omitted strips."""
    curve = Fourier(rim, peak)
    grid, hits, arcs, ranges = split(curve, axes, proposals)
    b = curve.bound
    maximum = (b['speed'][0], b['envelope0'], b['wave0'])
    fourth = (b['speed'][4], b['envelope4'], b['wave4'])
    total = [ZERO]*3
    truncation = [F(0)]*3
    details = []
    for j, (a, z, pair) in enumerate(arcs):
        width = z-a
        n = ceil(F(width.hi*PANELS, PERIOD.lo))
        center = tuple(Box.point(axis[i]) for axis, i in zip(grid, pair, strict=True))
        sums = [ZERO]*3
        for i in range(2*n+1):
            theta = a+width.times(i).over(2*n)
            weight = 1 if i in (0, 2*n) else 2 if i % 2 == 0 else 4
            for l, value in enumerate(curve.integrands(theta, center)):
                sums[l] = sums[l]+value.times(weight)
        arc = dict(index=j, start=a.ends()[0], stop=z.ends()[1], panels=n,
                   x_mm=grid[0][pair[0]], z_mm=grid[1][pair[1]],
                   exit_axis='xz'[hits[j][0]] if j < len(hits) else 'seam',
                   exit_mm=hits[j][1] if j < len(hits) else '')
        factor = F(width.hi, UNIT)**5/(2880*n**4)
        for l, key in enumerate(NAMES):
            val = (sums[l]*width).over(6*n)
            err = factor*fourth[l]
            total[l] = total[l]+val
            truncation[l] += err
            arc[key+'_low'], arc[key+'_high'] = val.widen(err).ends()
        details.append(arc)
    certificates = {}
    for i, key in enumerate(NAMES):
        strips = len(hits)*2*GAP*maximum[i]
        lo, hi = total[i].widen(truncation[i]+strips).ends()
        require(hi-lo < F(2, 10**6), 'quadrature enclosure too wide')
        certificates[key] = dict(low=lo, high=hi, fourth=fourth[i],
                                 quadrature=truncation[i], crossings=strips,
                                 rounding=(total[i].hi-total[i].lo)*F(1, 2*UNIT))
    return dict(b, ranges=ranges), certificates, details
