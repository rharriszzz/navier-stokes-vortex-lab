"""R416. Initial vertical positions in steps from two equally shifted reference centers.

A placement records the origin's phase cell, the reference cell and
the signed difference between their center marks. Shifts are unwrapped.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from itertools import pairwise, product

from .ring_alignment import FAMILIES, FINE, validate
from .ring_components import Grid
from .ring_hidden import PATTERNS
from .ring_origin import MODES, bounds, changes

KEPT = ('none', 'facing', 'far', 'both', 'difference')


@dataclass(frozen=True)
class Placement:
    cell: str
    target: str
    crossing: int
    phase: F
    shift: F


def offsets(d: F) -> list[F]:
    """Include both signs at a half step, even when the effective phases agree."""
    validate(d)
    h = F(d)/2
    return sorted({-h,h,*((s+h)%d-h for s in changes(d))})


def parts(d: F, mode: str):
    """Endpoints and open intervals of signed shifts or bounds on magnitude."""
    if mode not in MODES:
        raise ValueError('unknown shift mode')
    if mode!='fixed':
        yield from bounds(d)
        return
    cuts = offsets(d)
    for lo,hi in pairwise(cuts):
        yield lo,lo,lo
        yield lo,hi,(lo+hi)/2
    yield cuts[-1],cuts[-1],cuts[-1]


def check_amount(d: F, mode: str, amount: F):
    validate(d)
    if mode not in MODES or type(amount) not in (int,F):
        raise ValueError('expected an exact shift or radius')
    if abs(amount)>F(d)/2 or (mode!='fixed' and amount<0):
        raise ValueError('expected |s| ≤ δ/2 or 0 ≤ ρ ≤ δ/2')


def shifts(d: F, mode: str, amount: F):
    check_amount(d,mode,amount)
    if mode=='fixed':
        yield F(amount)
        return
    cuts = sorted({-F(amount),F(amount),*(v for v in offsets(d) if abs(v)<=amount)})
    for a,b in pairwise(cuts):
        yield a
        yield (a+b)/2
    yield cuts[-1]


@lru_cache(maxsize=1024)
def placements(d: F, s: F) -> tuple[Placement, ...]:
    """φ and φ+s−nδ both lie in (−δ/2, δ/2]. Then n = m(0)−m(−s)."""
    check_amount(d,'fixed',s)
    if not FINE < d < 1:
        return ()
    arcs = {j: a.arc(d) for j,a in PATTERNS.items()}
    out = []
    for cell,target,n in product(PATTERNS,PATTERNS,(-1,0,1)):
        l,u = arcs[cell]
        a,b = arcs[target]
        lo,hi = max(l,a+n*d-s),min(u,b+n*d-s)
        if lo<hi:
            out.append(Placement(cell,target,n,((lo+hi)/2)%d,F(s)))
    return tuple(out)


@lru_cache(maxsize=512)
def options(d: F, mode: str, amount: F, family: str):
    """One witness per possible pair of reference cells and center counts."""
    if family not in FAMILIES:
        raise ValueError('unknown movement family')
    blocks = [placements(d,s) for s in shifts(d,mode,amount)]
    if mode=='separate':
        blocks = [tuple(p for block in blocks for p in block)]
    result = {}
    for block in blocks:
        for a,b in product(*(tuple(p for p in block if p.cell==key) for key in family)):
            result.setdefault((a.crossing,b.crossing,a.target,b.target),(a,b))
    return tuple(result.values())


def levels(drawing: int, cell: str) -> tuple[int,int]:
    """Two vertical mark indices relative to the saved original center."""
    if cell not in PATTERNS or type(drawing) is not int or not 0<=drawing<25:
        raise ValueError('unknown drawing or cell')
    grid = Grid(PATTERNS['A'],PATTERNS[cell])
    f,b = divmod(drawing,5)
    return grid.positions[f][1],grid.positions[b][1]


def starting(drawing: int, where: Placement) -> tuple[int,int]:
    f,b = levels(drawing,where.cell)
    return f+where.crossing,b+where.crossing


def fields(start: tuple[int,int], kept: str) -> tuple[int,...]:
    if kept not in KEPT:
        raise ValueError('unknown starting counts')
    f,b = start
    return {'none':(), 'facing':(f,), 'far':(b,), 'both':start, 'difference':(f-b,)}[kept]


def differences(i: int, k: int, family: str) -> tuple[int,int]:
    if family not in FAMILIES:
        raise ValueError('unknown movement family')
    a,b = levels(i,family[0]),levels(k,family[1])
    return a[0]-b[0],a[1]-b[1]


def match(d: F, mode: str, amount: F, family: str, delta: tuple[int,int], kept: str, gaps: bool):
    """Given the vertical differences before counting reference crossings, test equality."""
    if type(gaps) is not bool:
        raise ValueError('expected a boolean gap flag')
    f,b = delta
    target = fields((0,0),kept)
    for p,q in options(d,mode,amount,family):
        if gaps and p.target!=q.target:
            continue
        diff = p.crossing-q.crossing
        if fields((f+diff,b+diff),kept)==target:
            return p,q
    return None


def first(d: F, mode: str, family: str, delta: tuple[int,int], kept: str, gaps: bool):
    """First admissible radius, if any. A False equality flag gives an open bound."""
    if mode not in ('common','separate'):
        raise ValueError('choose a bounded shift interpretation')
    for lo,hi,r in parts(d,mode):
        if match(d,mode,r,family,delta,kept,gaps):
            return lo, lo==hi
    return None
