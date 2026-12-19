"""R322. Enclose the sign of isobar curvature between water samples.

Evaluate the existing Helmholtz expression on bivariate Taylor series
with decimal interval coefficients. Only for the near-ambient rectangle.
No CoolProp property call or interpolation is used in the enclosure.
"""
from decimal import Decimal as D, localcontext
from math import factorial

from .liquid_helmholtz_check import Helmholtz


class Interval:
    """Closed decimal bounds. Widen each rounded operation by one neighbor."""
    __slots__ = ('lo', 'hi')

    def __init__(self, lo, hi=None):
        self.lo = D(lo)
        self.hi = self.lo if hi is None else D(hi)
        if self.lo > self.hi:
            raise ValueError('empty interval')

    def widen(self):
        return Interval(self.lo.next_minus(), self.hi.next_plus())

    def __neg__(self):
        return Interval(self.hi.copy_negate(), self.lo.copy_negate())

    def __add__(self, other):
        b = interval(other)
        return Interval(self.lo+b.lo, self.hi+b.hi).widen()

    __radd__ = __add__

    def __sub__(self, other):
        return self+(-interval(other))

    def __rsub__(self, other):
        return -self+other

    def __mul__(self, other):
        b = interval(other)
        values = self.lo*b.lo, self.lo*b.hi, self.hi*b.lo, self.hi*b.hi
        return Interval(min(values), max(values)).widen()

    __rmul__ = __mul__

    def __truediv__(self, other):
        b = interval(other)
        if b.lo <= 0 <= b.hi:
            raise ZeroDivisionError('interval contains zero')
        return self*Interval(1/b.hi, 1/b.lo).widen()

    def ln(self):
        if self.lo <= 0:
            raise ValueError('nonpositive log argument')
        return Interval(self.lo.ln(), self.hi.ln()).widen()

    def exp(self):
        return Interval(self.lo.exp(), self.hi.exp()).widen()

    def intersect(self, other):
        return Interval(max(self.lo, other.lo), min(self.hi, other.hi))


def interval(value):
    return value if isinstance(value, Interval) else Interval(value)


ORDER = 5
ZERO = (0, 0)


class Series:
    """Coefficients of powers of (delta rho, delta T) through total degree 5."""
    def __init__(self, terms):
        self.terms = terms

    def __add__(self, other):
        terms = self.terms.copy()
        for k, b in series(other).terms.items():
            terms[k] = terms[k]+b if k in terms else b
        return Series(terms)

    __radd__ = __add__

    def __neg__(self):
        return Series({k: -v for k, v in self.terms.items()})

    def __sub__(self, other):
        return self+(-series(other))

    def __rsub__(self, other):
        return -self+other

    def __mul__(self, other):
        terms = {}
        right = series(other).terms
        for (i, j), a in self.terms.items():
            for (k, l), b in right.items():
                if i+j+k+l <= ORDER:
                    index = i+k, j+l
                    v = a*b
                    terms[index] = terms[index]+v if index in terms else v
        return Series(terms)

    __rmul__ = __mul__

    def _compose(self, coefficients):
        # Formal Taylor expansion about the constant term. No remainder
        # matters to derivatives through ORDER because the increment starts at 1.
        change = Series({k: v for k, v in self.terms.items() if k != ZERO})
        value = series(coefficients[-1])
        for term in reversed(coefficients[:-1]):
            value = change*value+term
        return value

    def __pow__(self, exponent):
        if exponent == 0:
            return series(1)
        if exponent == 1:
            return self
        if exponent == 2:
            return self*self
        x = self.terms[ZERO]
        # Include rounding of the critical exponent 1/(2 beta).
        n = interval(exponent).widen()
        coefficients = [(n*x.ln()).exp()]
        for k in range(1, ORDER+1):
            coefficients.append(coefficients[-1]*(n-(k-1))/(x*k))
        return self._compose(coefficients)

    def __rtruediv__(self, other):
        return self**(-1)*other

    def ln(self):
        x = self.terms[ZERO]
        inv = Interval(1)/x
        coefficients = [x.ln()]
        for k in range(1, ORDER+1):
            coefficients.append(inv/k)
            inv = -inv/x
        return self._compose(coefficients)

    def exp(self):
        y = self.terms[ZERO].exp()
        return self._compose([y/factorial(k) for k in range(ORDER+1)])


def series(value):
    return value if isinstance(value, Series) else Series({ZERO: interval(value)})


def derivatives(eos, rho, temp):
    """Derivatives of specific Helmholtz energy f = R T alpha, in SI units."""
    r = Series({ZERO: rho, (1, 0): Interval(1)})
    t = Series({ZERO: temp, (0, 1): Interval(1)})
    d = r*(Interval(1)/Interval(eos.rc).widen())
    tau = eos.tc/t
    f = t*Interval(eos.R).widen()*eos.alpha(d, tau)
    return {(i, j): a*(factorial(i)*factorial(j)) for (i, j), a in f.terms.items()}


def centered(eos, r, t):
    """Intersect direct derivative bounds with successively sharper mean values."""
    rc, tc = (r.lo+r.hi)/2, (t.lo+t.hi)/2
    center = derivatives(eos, Interval(rc), Interval(tc))
    bound = derivatives(eos, r, t)
    for degree in reversed(range(ORDER)):
        for i in range(degree+1):
            j = degree-i
            estimate = center[i, j]+(r-rc)*bound[i+1, j]+(t-tc)*bound[i, j+1]
            bound[i, j] = bound[i, j].intersect(estimate)
    return bound


class UnresolvedDerivatives(ArithmeticError):
    """Try a smaller box when a derivative bound straddles zero."""


def properties(r, t, f):
    """Use p = r² f_r, e = f - T f_T, then implicit differentiation of p."""
    pr = 2*r*f[1, 0]+r*r*f[2, 0]
    pt = r*r*f[1, 1]
    cv = -t*f[0, 2]
    if min(pr.lo, pt.lo, cv.lo) <= 0:
        raise UnresolvedDerivatives
    prr = 2*f[1, 0]+4*r*f[2, 0]+r*r*f[3, 0]
    prt = 2*r*f[1, 1]+r*r*f[2, 1]
    ptt = r*r*f[1, 2]
    dt = -pr/pt
    ddt = -(prr+2*prt*dt+ptt*dt*dt)/pt
    er = f[1, 0]-t*f[1, 1]
    err = f[2, 0]-t*f[2, 1]
    ert = -t*f[1, 2]
    ett = -f[0, 2]-t*f[0, 3]
    curvature = 2*(er+cv*dt)+r*(err+2*ert*dt+ett*dt*dt+cv*ddt)
    return dict(pr_T=pr, pt=pt, cv=cv, curvature=curvature)


def enclose():
    """Cover the entire rectangle. Split inconclusive boxes up to depth 8."""
    with localcontext() as ctx:
        ctx.prec = 36
        eos = Helmholtz()
        r = Interval('997.7', '998.7')
        t = Interval('291.15', '295.15')
        pressures = []
        for rho, temp in ((r.lo, t.hi), (r.hi, t.lo)):
            f = derivatives(eos, Interval(rho), Interval(temp))
            pressures.append(Interval(rho)*rho*f[1, 0])
        if not pressures[0].hi < 101325 < pressures[1].lo:
            raise ValueError('pressure bracket')
        boxes = [(r, t, 0)]
        verified = []
        while boxes:
            a, b, depth = boxes.pop()
            f = centered(eos, a, b)
            try:
                bounds = properties(a, b, f)
                if bounds['curvature'].hi < 0:
                    verified.append(bounds)
                    continue
            except UnresolvedDerivatives:
                pass
            if depth == 8:
                return dict(verified=False, reason='subdivision limit')
            # Smaller relative changes in T tame cancellation in the high
            # powers of inverse temperature.
            if b.hi-b.lo > a.hi-a.lo:
                mid = (b.lo+b.hi)/2
                boxes.extend((a, sub, depth+1) for sub in (Interval(b.lo, mid), Interval(mid, b.hi)))
            else:
                mid = (a.lo+a.hi)/2
                boxes.extend((sub, b, depth+1) for sub in (Interval(a.lo, mid), Interval(mid, a.hi)))
        return dict(verified=True, boxes=len(verified), digits=ctx.prec,
                    pressure_bracket=[str(pressures[0].hi), str(pressures[1].lo)],
                    bounds={k: [str(min(z[k].lo for z in verified)),
                                str(max(z[k].hi for z in verified))] for k in verified[0]})
