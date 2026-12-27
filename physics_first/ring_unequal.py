"""R417. Exact reference misalignment bounds in units of the grid spacing.

Use x=(1-δ)/δ and y=ρ/δ only inside the open spacing range.
Each affine line is c + m*x. Source cells and reference cells exclude
their lower endpoint. The absolute shift bounds are closed.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import pairwise, product
from typing import NamedTuple

from .ring_alignment import FAMILIES, FINE, validate

HALF = F(1,2)
MODES = ('common','separate')
KEPT = ('difference','both')


@dataclass(frozen=True,order=True)
class Line:
    c: F
    m: F = F(0)

    def __call__(self,x):
        return self.c+self.m*x

    def __sub__(self,other):
        return Line(self.c-other.c,self.m-other.m)

    def __add__(self,other):
        return Line(self.c+other.c,self.m+other.m)

    def divide(self,k):
        return Line(F(self.c,k),F(self.m,k))


ZERO,ONE = Line(F(0)), Line(F(1))
H,W = Line(HALF),Line(F(0),F(1))
L = ONE-W-W
CELLS = {'A':(W-H,H-W), 'B':(ZERO-H,W-H), 'C':(H-W,H), '-':(ZERO-H,H)}
LINES = (ZERO,W,W.divide(2),L.divide(2),W+W,L,H)


class Path(NamedTuple):
    af: int
    ab: int
    bf: int
    bb: int
    facing: str
    far: str


@dataclass(frozen=True)
class Case:
    family: str
    df: int
    db: int
    mode: str
    kept: str
    gaps: bool

    def __post_init__(self):
        allowed={'AB':((-1,0),(-1,1)),'AC':((0,1),(-1,1))}
        if (self.family not in allowed or (self.df,self.db) not in allowed[self.family] or
                self.mode not in MODES or self.kept not in KEPT or type(self.gaps) is not bool):
            raise ValueError('unknown drawing pattern or observation')

    @property
    def need(self):
        return self.db-self.df


def cases():
    for family,n,mode,kept,gaps in product(FAMILIES,(1,2),MODES,KEPT,(False,True)):
        df,db = (-1,1) if n==2 else (-1,0) if family=='AB' else (0,1)
        yield Case(family,df,db,mode,kept,gaps)


def paths(case):
    """Enumerate center index changes, then target cells if gaps are kept."""
    a = (-1,0,1)
    b = (-1,0) if case.family=='AB' else (0,1)
    for af,ab,bf,bb in product(a,a,b,b):
        if abs(af-ab)>1 or abs(bf-bb)>1:
            continue
        f,r = case.df+af-bf, case.db+ab-bb
        if f!=r or (case.kept=='both' and f):
            continue
        for p,q in product('ABC' if case.gaps else '-',repeat=2):
            yield Path(af,ab,bf,bb,p,q)


def windows(family,path):
    """Each row contains source, facing target, far target, all lifted."""
    def lift(target,n):
        l,u=CELLS[target]
        j=Line(F(n))
        return l+j,u+j
    return tuple((CELLS[key],lift(path.facing,f),lift(path.far,b))
                 for key,f,b in zip(family,path[:4:2],path[1:4:2],strict=True))


def undominated(lines):
    """Preserve the maximum on the whole interval 0 ≤ x ≤ 1/2."""
    unique=set(lines)
    return tuple(sorted(p for p in unique if not any(
        q!=p and q.c>=p.c and q(HALF)>=p(HALF) for q in unique)))


@dataclass(frozen=True)
class Limits:
    path: Path
    strict: tuple[Line,...]    # all < 0
    lower: tuple[Line,...]     # all < y

    def threshold(self,x):
        if any(p(x)>=0 for p in self.strict):
            return None
        p=max(self.lower,key=lambda f:f(x))
        return p if p(x)<HALF else None


def constraints(case,path):
    """Eliminate the two shifts and the two phases by interval intersection."""
    a,b=windows(case.family,path)
    strict,lower=[],[]

    def compare(left,right,extra):
        for i,(l,_) in enumerate(left):
            for j,(_,u) in enumerate(right):
                line=l-u+extra
                k=int(i!=0)+int(j!=0)
                if k:
                    lower.append(line.divide(k))
                else:
                    strict.append(line)

    compare(a,a,ZERO)
    compare(b,b,ZERO)
    if case.mode=='common':
        lo,hi=[],[]
        for (al,au),(bl,bu) in zip(a[1:],b[1:],strict=True):
            lo.append(al-bu)
            hi.append(au-bl)
            compare(a,b,bl-au)
            compare(b,a,al-bu)
        strict.extend(l-u for l,u in product(lo,hi))
    return Limits(path,undominated(strict),undominated(lower))


@cache
def plans(case):
    return tuple(constraints(case,p) for p in paths(case))


@cache
def best(case,x):
    """First feasible radius in step units. Equality never works for these cases."""
    if type(x) not in (F,int) or not 0<x<HALF:
        raise ValueError('expected a spacing strictly between ⅔ and 1 µm')
    valid=[]
    for group in plans(case):
        p=group.threshold(x)
        if p is not None:
            valid.append((p(x),p,group.path))
    return min(valid,default=None)


def formula(case,x):
    """Simple closed form, checked against all path inequalities at every cut."""
    if case.need==1:
        if not case.gaps:
            return ZERO
        if case.mode=='common':
            return W if x<F(1,4) else None
        return W.divide(2) if x<=F(1,3) else L.divide(2)
    if case.mode=='common':
        return None
    if not case.gaps:
        return W
    if x==F(1,4):
        return None
    return W+W if x<F(1,4) else L if x<F(1,3) else W


@cache
def cuts(case):
    """Every change of feasibility, active line, minimizing path or formula."""
    lines=set(LINES)
    for group in plans(case):
        lines.update(group.strict)
        lines.update(group.lower)
    points={F(0),HALF,F(1,4),F(1,3)}
    for p,q in product(lines,repeat=2):
        if p.m!=q.m:
            x=F(q.c-p.c,p.m-q.m)
            if 0<x<HALF:
                points.add(x)
    return tuple(sorted(points))


def regions(case):
    for lo,hi in pairwise(cuts(case)):
        if lo:
            yield lo,lo,lo
        yield lo,hi,(lo+hi)/2


def threshold(case,d):
    validate(d)
    if FINE<d<1:
        solution=best(case,(1-d)/d)
        if solution is not None:
            return d*solution[0]
    return None


class Drawing(NamedTuple):
    phase: F
    facing: F
    far: F


def midpoint(l,u):
    if not l<u:
        raise ArithmeticError('empty strict interval')
    return (l+u)/2


def witness(case,d,r):
    """Construct interior phase and shift choices, returning physical µm."""
    validate(d,e=r)
    first=threshold(case,d)
    if first is None or r<=first:
        return None
    x,y=(1-d)/d,r/d
    _,_,path=best(case,x)
    a,b=tuple(tuple((l(x),u(x)) for l,u in row) for row in windows(case.family,path))

    def interval(row):
        (l,u),(f,g),(s,t)=row
        return max(l,f-y,s-y),min(u,g+y,t+y)
    la,ua=interval(a)
    lb,ub=interval(b)
    if case.mode=='common':
        lo=max(la-ub,*(l-v for (l,_),(_,v) in zip(a[1:],b[1:],strict=True)))
        hi=min(ua-lb,*(u-p for (_,u),(p,_) in zip(a[1:],b[1:],strict=True)))
        diff=midpoint(lo,hi)
        alpha=midpoint(max(la,lb+diff),min(ua,ub+diff))
        beta=alpha-diff
    else:
        alpha,beta=midpoint(la,ua),midpoint(lb,ub)
    def choose(z,row,w,other):
        s=[]
        for j in (1,2):
            lo,hi=row[j]
            low,high=max(-y,lo-z),min(y,hi-z)
            if case.mode=='common':
                l,u=other[j]
                low,high=max(low,l-w),min(high,u-w)
            s.append(d*midpoint(low,high))
        return Drawing((z*d)%d,*s)
    return path,choose(alpha,a,beta,b),choose(beta,b,alpha,a)
