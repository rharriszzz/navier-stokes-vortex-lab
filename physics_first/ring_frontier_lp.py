"""Additional R405 check. Optimize the original errors at both rational bounds on √3.

Run separately on a generated directory. Uses the R399 exact simplex,
no first-match formulas to set a constraint and no vertex or hull code.
"""
import argparse
import csv
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

from .ring_allowance import _solve
from .ring_radius import require


def dot(row, point):
    return sum(x*y for x,y in zip(row, point, strict=True) if x)


def check(rows, x, dual):
    """Certify min x[0] subject to A x ≤ b, x ≥ 0, using nonnegative multipliers."""
    require(len(dual) == len(rows) and min(x) >= 0 and min(dual) >= 0, 'signs')
    require(all(dot(a,x) <= b for a,b in rows), 'primal inequality')
    for j,col in enumerate(zip(*(a for a,b in rows),strict=True)):
        require(dot(col,dual) >= -int(j==0), 'dual inequality')
    require(x[0] == -dot([b for a,b in rows],dual), 'duality gap')


def equations(row, root):
    """Substitute each appearance of each coordinate and reference directly."""
    i,j,k,l = (int(row[f]) for f in ('first_a','second_a','first_b','second_b'))
    s = 1 if row['order'] == 'same' else -1
    q = (0, -1, 1, -root, root)   # twice the projected coordinate
    for side in (0,1):
        a = Counter()
        gap = 0
        for t,v in ((i,-1),(j,1),(k,s),(l,-s)):
            pos = divmod(t,5)[side]
            name = 0 if row['problem']=='original' and not pos else 5*side+pos
            a[name] += v
            a[10+t] += v
            gap += q[pos]*v
        require(sum(a[j] for j in range(10)) == sum(a.values()) == 0, 'constant terms')
        yield a,F(gap,2)


def optimum(system, given, value):
    """Translate errors to [0,h] and [0,2g]. Each constant cancels on its side."""
    require(given in ('h','g') and value >= 0, 'invalid fixed parameter')
    free = sorted({j for a,b in system for j,c in a.items() if c})
    rows = []
    for a,b in system:
        for sign in (-1,1):
            rows.append(([0]+[sign*a[j] for j in free], -sign*b))
    for index,j in enumerate(free,1):
        name,scale = ('h',1) if j < 10 else ('g',2)
        c = [0]*(1+len(free))
        c[index] = 1
        if name != given:
            c[0] = -scale
        rows.append((c,scale*value if name == given else 0))
    x,dual = _solve(rows,1+len(free))
    check(rows,x,dual)
    return x[0]


def audit(folder: Path):
    d,r = 10**19,17320508075688772935
    require(r*r < 3*d*d < (r+1)**2, 'invalid enclosure')
    with (folder/'bounds.csv').open(newline='') as stream:
        data = list(csv.DictReader(stream))
    require(len(data) == 3290, 'order inventory')
    count = interior = 0
    for root in (F(r,d), F(r+1,d)):
        g = (3*root-2)/48
        for n,row in enumerate(data,1):
            def length(name):
                x,z,den = (int(row[name+suffix]) for suffix in ('_x','_z','_den'))
                return (x+z*root)/den

            require(int(row['geometry']) == n, 'missing geometry')
            system = list(equations(row,root))
            require(optimum(system,'g',g) == length('half_h'), 'wrong first h')
            count += 1
            lo,hi = length('spacing'),length('zero_h')
            for h in sorted({(2*lo+hi)/3,(lo+2*hi)/3}):
                expected = max(0, (length('two')-h)/2, (length('four')-h)/4)
                require(optimum(system,'h',h) == expected, 'wrong first g')
                count += 1
                interior += int(lo < h < hi)
    print(f'{count} exact optima with primal and dual checks, including {interior} interior h.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    audit(parser.parse_args().folder)
