"""Independent R439 quadrature using only the standard library and saved numbers.

Run at repository root. No imports from the generator. The convergence
check supports the integer enclosures and does not replace their proof.
"""
import argparse
from csv import DictReader
from decimal import Decimal as D, localcontext
from fractions import Fraction
from functools import lru_cache
from math import cos, pi
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]/'docs/physics-first'
STUDY = DOCS/'r439'
TERMS = ('length', 'envelope', 'wave', 'tangential', 'area')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(folder, name, **fields):
    with (folder/(name+'.csv')).open(newline='') as stream:
        return [r for r in DictReader(stream) if all(r[k] == v for k, v in fields.items())]


def rational(value):
    f = Fraction(value)
    return D(f.numerator)/f.denominator


def binary(value):
    return D.from_float(float(value))


def circle_constant():
    a, b, s, n = D(1), D(2).sqrt()/2, D(1)/4, 1
    for _ in range(7):
        m = (a+b)/2
        s -= n*(a-m)**2
        a, b, n = m, (a*b).sqrt(), n*2
    return (a+b)**2/(4*s)


def trig(x, tau):
    k = int((x*4/tau).to_integral_value())
    y = x-k*tau/4
    p, s, c = -y*y, y, D(1)
    a, b = s, c
    for j in range(2, 46, 2):
        a, b = a*p/(j*(j+1)), b*p/(j*(j-1))
        s += a
        c += b
    return ((s, c), (c, -s), (-s, -c), (-c, s))[k % 4]


@lru_cache(None)
def gauss(order):
    result = []
    for i in range(1, order+1):
        x = D(cos(pi*(i-.25)/(order+.5)))   # Only a starting point for Newton.
        for _ in range(8):
            a, b = D(1), x
            for n in range(2, order+1):
                a, b = b, ((2*n-1)*x*b-(n-1)*a)/n
            d = order*(a-x*b)/(1-x*x)
            if abs(b) < D('1e-44'):
                break
            x -= b/d
        check(abs(b) < D('1e-44'), 'Legendre root')
        result.append((x, 2/((1-x*x)*d*d)))
    for n in range(2*order):
        moment = sum(w*(x**n) for x, w in result)
        check(abs(moment-D(1+(-1)**n)/(n+1)) < D('1e-41'), 'Gauss moments')
    return result


def point(row):
    return binary(row['x_mm']), binary(row['z_mm'])


class Outline:
    def __init__(self, geometry, side, peak, nodes):
        self.tau = 2*circle_constant()
        self.sign = 1 if side == 'facing' else -1
        self.center = point(geometry[0])
        self.peak = peak
        self.nodes = nodes
        check([int(r['mode']) for r in geometry] == list(range(65)), 'mode list')
        check(all(point(r) == self.center and int(r['sign']) == self.sign for r in geometry),
              'origin or sign')
        self.modes = [(binary(r['real']), binary(r['imag'])) for r in reversed(geometry)]

    def path(self, angle):
        # Evaluate P(z) and zP'(z) together by Horner's rule, using all modes.
        s, c = trig(angle, self.tau)
        a = b = u = v = D(0)
        for x, y in self.modes:
            u, v = c*u-s*v+a, s*u+c*v+b
            a, b = c*a-s*b+x, s*a+c*b+y
        dr = -s*u-c*v
        x, z = self.center
        return (x+a*c, z-self.sign*a*s), (dr*c-a*s, -self.sign*(dr*s+a*c))

    def crossing(self, r, other):
        lo, hi = rational(r['stop']), rational(other['start'])
        j, v = 'xz'.index(r['exit_axis']), rational(r['exit_mm'])
        check(Fraction(other['start'])-Fraction(r['stop']) == Fraction(1, 2**37),
              'strip width')
        check((self.path(lo)[0][j]-v)*(self.path(hi)[0][j]-v) < 0, 'edge bracket')
        x = (lo+hi)/2
        for _ in range(3):
            pos, dp = self.path(x)
            x -= (pos[j]-v)/dp[j]
        check(lo < x < hi and abs(self.path(x)[0][j]-v) < D('1e-44'), 'edge root')
        return x

    def integrate(self, lo, hi, center, order, lookup):
        sums = [D(0)]*len(TERMS)
        k = 2*self.tau
        for t, w in gauss(order):
            (x, z), (dx, dz) = self.path((lo+hi+t*(hi-lo))/2)
            d2 = (x-center[0])**2+(z-center[1])**2
            if lookup:
                check(d2 == min((x-a)**2+(z-b)**2 for a, b in self.nodes), 'wrong window')
            speed = (dx*dx+dz*dz).sqrt()
            distance = (d2+D(1)/24).sqrt()
            u, v = (trig(k*(p-c), self.tau)[0]/k for p, c in zip((x, z), self.peak))
            terms = (speed, distance*speed, self.sign*(v*dx-u*dz), u*dx+v*dz,
                     self.sign*((z-self.center[1])*dx-(x-self.center[0])*dz)/2)
            for j, value in enumerate(terms):
                sums[j] += w*value
        return [v*(hi-lo)/2 for v in sums]


def audit(folder, side, origin, nodes):
    tag = dict(side=side, origin=origin)
    geometry = rows(folder, 'geometry', **tag)
    peak = point(rows(folder, 'geometry', side=side, origin='peak', mode='0')[0])
    shape = Outline(geometry, side, peak, nodes)
    arcs = rows(folder, 'arcs', **tag)
    check([int(r['index']) for r in arcs] == list(range(27)), 'arc list')
    check(rational(arcs[0]['start']) == 0 and arcs[-1]['exit_axis'] == 'seam'
          and abs(rational(arcs[-1]['stop'])-shape.tau) < D('1e-35'), 'period')
    roots = [D(0)]+[shape.crossing(r, t) for r, t in zip(arcs, arcs[1:])]+[shape.tau]
    totals = [D(0)]*len(TERMS)
    change = D(0)
    for j, r in enumerate(arcs):
        c = rational(r['x_mm']), rational(r['z_mm'])
        check(c in nodes, 'unmeasured square')
        small = shape.integrate(rational(r['start']), rational(r['stop']), c, 48, False)
        for name, value in zip(TERMS[:3], small[:3], strict=True):
            check(rational(r[name+'_low']) < value < rational(r[name+'_high']), 'arc '+name)
        a = shape.integrate(roots[j], roots[j+1], c, 32, False)
        b = shape.integrate(roots[j], roots[j+1], c, 48, True)
        for i, (u, v) in enumerate(zip(a, b, strict=True)):
            change = max(change, abs(u-v))
            totals[i] += v
    check(change < D('1e-13'), '32 and 48 point rules')
    certs = rows(folder, 'enclosures', **tag)
    check([r['quantity'] for r in certs] == list(TERMS[:3]), 'certificates')
    for r, value in zip(certs, totals[:3], strict=True):
        check(rational(r['low']) < value < rational(r['high']), 'total enclosure')
        check(abs(value-binary(r['center'])) < D('1e-12'), 'central integral')
    recovered = rows(folder, 'recovery', **tag)
    check([r['method'] for r in recovered] == ['fine', 'independent'], 'recovery methods')
    for r in recovered:
        check(abs(totals[-1]-binary(r['area_mm2'])) < D('1e-8'), 'area')
    check(abs(totals[3]) < D('1e-26'), 'circulation')
    return totals, change


def verify(folder):
    data = rows(DOCS/'r379', 'velocities', case='lower', width_mm='0.5')
    nodes = {point(r) for r in data}
    check(len(data) == len(nodes) == 220, 'addresses')
    with localcontext() as ctx:
        ctx.prec = 50
        for side in ('facing', 'far'):
            for origin in ('peak', 'line'):
                result, delta = audit(folder, side, origin, nodes)
                print(side, origin, ' '.join(f'{k}={v:.18g}' for k, v in zip(TERMS, result)),
                      f'max_rule_change={delta:.5g}')
    print('Verified 104 crossings, 108 arcs and 12 full integrals against all 220 centers.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=STUDY)
    verify(parser.parse_args().folder)
