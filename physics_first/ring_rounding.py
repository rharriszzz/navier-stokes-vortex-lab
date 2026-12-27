"""R406. A single ruler for both signed displacements on one map.

All lengths are in µm. The unknown location of the mark nearest zero
is a convenient representative of phase modulo the increment.
"""
from dataclasses import dataclass
from functools import total_ordering
from itertools import permutations, product
from math import gcd, isqrt


@total_ordering
@dataclass(frozen=True)
class Length:
    """(x + z√3)/den. Reduce exactly, including after a change of scale."""

    x: int
    z: int = 0
    den: int = 1

    def __post_init__(self):
        if not all(type(n) is int for n in (self.x, self.z, self.den)) or self.den <= 0:
            raise ValueError('expected integer coefficients and positive denominator')
        factor = gcd(self.x, self.z, self.den)
        if factor != 1:
            for key in ('x', 'z', 'den'):
                object.__setattr__(self, key, getattr(self, key)//factor)

    def __neg__(self):
        return Length(-self.x, -self.z, self.den)

    def __add__(self, other):
        return Length(self.x*other.den + other.x*self.den,
                      self.z*other.den + other.z*self.den, self.den*other.den)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, n: int):
        return Length(self.x*n, self.z*n, self.den)

    def __truediv__(self, n: int):
        return Length(self.x, self.z, self.den*n)

    def __lt__(self, other):
        if not isinstance(other, Length):
            return NotImplemented
        x = self.x*other.den - other.x*self.den
        z = self.z*other.den - other.z*self.den
        return (x if x*x > 3*z*z else z) < 0

    def floor(self) -> int:
        root = isqrt(3*self.z*self.z)
        # A nonzero irrational term is never exactly integral.
        return (self.x + (root if self.z >= 0 else -root-1)) // self.den

    def steps(self, delta) -> int:
        """Floor of self/delta, rationalizing before the integer division."""
        if delta <= ZERO:
            raise ValueError('expected a positive increment')
        d = delta.x**2 - 3*delta.z**2
        f = delta.den if d > 0 else -delta.den
        return Length(f*(self.x*delta.x - 3*self.z*delta.z),
                      f*(self.z*delta.x - self.x*delta.z), self.den*abs(d)).floor()

    @property
    def decimal(self) -> str:
        n = (self*10**9 + HALF).floor()
        whole, digits = divmod(abs(n), 10**9)
        return f'{"-" if n < 0 else ""}{whole}.{digits:09d}'


ZERO = Length(0)
HALF = Length(1, 0, 2)
START = HALF/2
STOP = Length(2)
A = Length(0, 1, 2)
Q = (ZERO, -HALF, HALF, -A, A)  # center, left, right, down, up
Marks = tuple[int, int, int, int, int]


def record(delta: Length, phase: Length) -> Marks:
    """Raw mark numbers. An exact halfway displacement uses the higher mark."""
    if not ZERO <= phase < delta:
        raise ValueError('expected 0 ≤ phase < increment')
    return tuple((q - phase + delta/2).steps(delta) for q in Q)


def relative(marks: Marks) -> Marks:
    return tuple(n-marks[0] for n in marks)


def movement(marks: Marks, first: int, second: int) -> tuple[int, int]:
    """Facing and far movements in whole steps. Their common origin cancels."""
    if not (0 <= first < 25 and 0 <= second < 25):
        raise ValueError('unknown tracing')
    a, b = divmod(first, 5)
    c, d = divmod(second, 5)
    return marks[c]-marks[a], marks[d]-marks[b]


@dataclass(frozen=True)
class Band:
    """Mark differences possible for lo < δ < hi. A missing hi means infinity."""

    marks: Marks
    lo: Length
    hi: Length | None

    def contains(self, delta: Length) -> bool:
        return self.lo < delta and (self.hi is None or delta < self.hi)

    def phase(self, delta: Length) -> tuple[Length, Length]:
        """Complete phase arc (lower, upper] modulo δ. It may wrap through zero."""
        if not self.contains(delta):
            raise ValueError('increment outside the open interval')
        residuals = [q - delta*n for q, n in zip(Q, self.marks, strict=True)]
        lower, upper = max(residuals) - delta/2, min(residuals) + delta/2
        if not -delta/2 <= lower < upper <= delta/2:
            raise ValueError('inconsistent phase interval')
        return lower, upper


def band(marks: Marks) -> Band | None:
    """Eliminate the rounded original by comparing every lower and upper bound."""
    if len(marks) != 5 or marks[0] != 0 or any(type(n) is not int for n in marks):
        raise ValueError('expected five integer differences from the original')
    lo, hi = ZERO, None
    for i, j in permutations(range(5), 2):
        # q_i - q_j < (1 + n_i - n_j) δ. Each comparison is strict.
        gap, weight = Q[i]-Q[j], 1+marks[i]-marks[j]
        if weight > 0:
            lo = max(lo, gap/weight)
        elif weight < 0:
            cut = (-gap)/(-weight)
            hi = cut if hi is None else min(hi, cut)
        elif gap >= ZERO:
            return None
        if hi is not None and lo >= hi:
            return None
    return Band(marks, lo, hi)


def bands() -> list[Band]:
    """All mark differences meeting [¼, 2] µm, with their unclipped bounds."""
    result = []
    # Each rounded difference is less than one step from the exact one.
    # For δ ≥ ¼ the magnitudes therefore cannot exceed 2 and 4.
    for left, right, down, up in product(range(3), range(3), range(5), range(5)):
        b = band((0, -left, right, -down, up))
        if b and b.lo < STOP and (b.hi is None or b.hi > START):
            result.append(b)
    return sorted(result, key=lambda b: (b.lo, b.marks))


def canonical(y: Length, delta: Length) -> Length:
    """Change from the signed mark at the origin to phase in [0, δ)."""
    if not -delta/2 < y <= delta/2:
        raise ValueError('expected the nearest mark to zero')
    return y if y >= ZERO else y+delta


def divisions(b: Band) -> list[Length]:
    """Split at every change of bounding line or crossing of phase zero.

    Twice each phase bound has form 2q_i − (2n_i ± 1) δ. Include
    crossings within each family, and with the zero line. Lower
    and upper lines cannot meet inside the feasible band.
    """
    lo = max(START, b.lo)
    hi = STOP if b.hi is None else min(STOP, b.hi)
    cuts = {lo, hi}
    if lo < HALF < hi:
        cuts.add(HALF)
    for sign in (-1, 1):
        lines = [(q*2, 2*n+sign) for q, n in zip(Q, b.marks, strict=True)]
        lines.append((ZERO, 0))
        for (a, m), (c, n) in permutations(lines, 2):
            if m > n:
                x = (a-c)/(m-n)
                if lo < x < hi:
                    cuts.add(x)
    return sorted(cuts)
