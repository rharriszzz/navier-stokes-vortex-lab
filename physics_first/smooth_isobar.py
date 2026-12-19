"""R324. Point enclosures and an independent radial integral for liquid water."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import fsum, log, pi
from pathlib import Path
from typing import NamedTuple

import CoolProp.CoolProp as CP
import numpy as np

from . import isobar_moments_check as prior
from .isobar_curvature import Interval as I, derivatives, properties
from .pressure_work_check import ROOT, P0
from .water_isobar import AMBIENT, Helmholtz, Liquid, flash_state, liquid_point

GRIDS = (24, 48, 96, 192)
DEN = (GRIDS[-1]//4)**2
DIGITS = 56
HOT = D('295.15')
INPUTS = {
    'r324/PLAN.md': '8335e7d59ab450ac9042a2ad35456dec4b8e1a152500b85b9068f584039473a8',
    'r323/controls.json': 'c31fc247abaf1b5a5a0e047c45c1f319bb884e0897952b171b1a9d6e1ad42603',
    '../../physics_first/isobar_moments.py': 'f5fbdb03138bf0c9a73374a00f012f445dd5eca2be2657d7541a26fc0716c37d',
    '../../physics_first/isobar_moments_check.py': 'ef74fa1a39ea57702421eca189c09faec25e35f17783df859bd09f03b0dea690',
    '../../physics_first/isobar_curvature.py': '49f724c30c8b9a692929f9ee26999dbe84bcbf6578203f359b0afea0a2115a69',
}


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')
    cover = json.loads((ROOT/'r322/controls.json').read_text())['water']['continuous']
    lo, hi = map(D, cover['bounds']['pr_T'])
    if not (cover['verified'] and 2150000 < lo <= hi < 2220000
            and D(cover['bounds']['curvature'][1]) < 0):
        raise ValueError('liquid branch or curvature')


def labels(n, shape):
    """Integer index for z = index / DEN. All centers include the endpoint guards."""
    if n not in GRIDS or shape not in ('ellipse', 'exchange', 'circle'):
        raise ValueError('grid or shape')
    y, x = (np.indices((n+1, n+1))-n//2)*(GRIDS[-1]//n)
    if shape == 'exchange':
        x, y = y, x
    return np.minimum(DEN, (4 if shape == 'circle' else 1)*x*x+4*y*y)


def midpoint(x):
    return (x.lo+x.hi)/2


def temperature(key):
    if not 0 <= key <= DEN:
        raise ValueError('radius')
    if key == DEN or key == 0:
        return I(HOT if key else HOT-4)
    return (HOT-4*(I(-key)/(DEN-key)).exp()).intersect(I(HOT-4, HOT))


def root_box(eos, temp):
    """Contract one isobar root and transport the Helmholtz derivatives to it."""
    center, _, _ = liquid_point(eos, midpoint(temp))
    point = derivatives(eos, I(center), temp)
    residual = P0-I(center)*center*point[1, 0]
    # The pressure derivative is bounded on the whole R322 rectangle.
    box = (center+residual/I(2150000, 2220000))
    hull = I(min(center, box.lo), max(center, box.hi))
    if hull.lo < D('997.7') or hull.hi > D('998.7'):
        raise ValueError('density bracket')
    wide = derivatives(eos, hull, temp)
    pr = 2*hull*wide[1, 0]+hull*hull*wide[2, 0]
    rho = box.intersect(center+residual/pr)
    f = {(i, j): value+(rho-center)*wide[i+1, j]
         for (i, j), value in point.items() if i+j <= 4}
    pressure = rho*rho*f[1, 0]
    if not pressure.lo <= P0 <= pressure.hi:
        raise ValueError('pressure enclosure')
    return rho, f


class Sample(NamedTuple):
    rho: I
    energy: I
    slope: I
    pr: I
    pe: I


def sample(r, t, f, datum):
    """Use p = r² f_r and e = f − T f_T with independent variables r, T."""
    props = properties(r, t, f)
    s = f[0, 0]-t*f[0, 1]-datum
    pe = props['pt']/props['cv']
    pr = props['pr_T']-pe*(f[1, 0]-t*f[1, 1])
    return Sample(r, r*s, s-r*pr/pe, pr, pe)


def curve(r, t, f):
    """T', T'', G'', G''' with respect to density along the isobar."""
    pr = 2*r*f[1, 0]+r*r*f[2, 0]
    pt = r*r*f[1, 1]
    prr = 2*f[1, 0]+4*r*f[2, 0]+r*r*f[3, 0]
    prt = 2*r*f[1, 1]+r*r*f[2, 1]
    ptt = r*r*f[1, 2]
    prrr = 6*f[2, 0]+6*r*f[3, 0]+r*r*f[4, 0]
    prrt = 2*f[1, 1]+4*r*f[2, 1]+r*r*f[3, 1]
    prtt = 2*r*f[1, 2]+r*r*f[2, 2]
    pttt = r*r*f[1, 3]
    a = -pr/pt
    b = -(prr+2*prt*a+ptt*a*a)/pt
    c = -(prrr+3*a*prrt+3*a*a*prtt+a**3*pttt+3*b*(prt+a*ptt))/pt
    er, et = f[1, 0]-t*f[1, 1], -t*f[0, 2]
    err, ert, ett = f[2, 0]-t*f[2, 1], -t*f[1, 2], -f[0, 2]-t*f[0, 3]
    errr, errt = f[3, 0]-t*f[3, 1], -t*f[2, 2]
    ertt, ettt = -f[1, 2]-t*f[1, 3], -2*f[0, 3]-t*f[0, 4]
    de = er+et*a
    dde = err+2*a*ert+a*a*ett+b*et
    ddde = errr+3*a*errt+3*a*a*ertt+a**3*ettt+3*b*(ert+a*ett)+c*et
    return a, b, 2*de+r*dde, 3*dde+r*ddde


def radial(eos, exterior, count):
    """Spatial quadrature in z, using neither face samples nor measured sums."""
    nodes, weights = np.polynomial.legendre.leggauss(count)
    mass, direct, parts = [], [], []
    for node, weight in zip(nodes, weights):
        z = (1+D.from_float(float(node)))/2
        decay = 4*(-z/(1-z)).exp()
        t = HOT-decay
        r, _, _ = liquid_point(eos, t)
        jet = derivatives(eos, I(r), I(t))
        a, b, g2, g3 = curve(r, t, {k: midpoint(v) for k, v in jet.items()})
        check = properties(I(r), I(t), jet)['curvature']
        if not check.lo <= g2 <= check.hi < 0:
            raise ValueError('isobar curvature')
        dt = decay/(1-z)**2
        ddt = dt*(2/(1-z)-1/(1-z)**2)
        dr = dt/a
        ddr = (ddt-b*dr*dr)/a
        mass.append(weight*float(r-exterior))
        direct.append(weight*float(z*dr**2*g3/g2))
        parts.append(-weight*float(dr+z*ddr)*log(float(-g2/5000000)))
    return dict(nodes=count, mass_per_ab=pi*fsum(mass)/2,
                coefficient=pi*fsum(direct)/12, by_parts=pi*fsum(parts)/12)


def check_quadrature(rows):
    ref = rows[-1]
    errors = [abs(row[key]/ref[base]-1) for row in rows for key, base in
              (('mass_per_ab', 'mass_per_ab'), ('coefficient', 'coefficient'),
               ('by_parts', 'coefficient'))]
    if not np.isfinite(errors).all() or max(errors) >= 1.e-6:
        raise ValueError(f'radial integral {rows}')
    return max(errors)


def compare(key, values, reference):
    """R320 absolute tolerances on density and energy, relative on derivatives."""
    gaps = [abs(float(x)-y) if i < 2 else abs(float(x)/y-1)
            for i, (x, y) in enumerate(zip(values, reference, strict=True))]
    if not np.isfinite(gaps).all() or any(x >= limit for x, limit in
            zip(gaps, (1.e-8, 1.e-6, 1.e-8, 1.e-8, 1.e-8))):
        raise ValueError(f'water state {key} {gaps}')
    return gaps


def generate():
    inputs()
    with localcontext() as ctx:
        ctx.prec = DIGITS
        eos, water = Helmholtz(), Liquid()
        flash = CP.AbstractState('HEOS', 'Water')
        t0 = I(AMBIENT)
        r0, f0 = root_box(eos, t0)
        datum = f0[0, 0]-t0*f0[0, 1]
        table = {}
        errors = []
        widths = []
        with (ROOT/'r320/isobar.csv').open() as stream:
            saved = {D(row['T']): row for row in csv.DictReader(stream)}
        keys = sorted(set(map(int, labels(GRIDS[-1], 'ellipse').flat)))
        for key in [None, *keys]:
            t = t0 if key is None else temperature(key)
            r, f = (r0, f0) if key is None else root_box(eos, t)
            state = sample(r, t, f, datum)
            rho, g, q, pr, pe = map(midpoint, state)
            values = (rho, g/rho, pr, pe, q)
            other, dp, inversion = flash_state(flash, float(midpoint(t)), water.e,
                                               (rho, g/rho+midpoint(datum)))
            errors.append([*compare(key, values, other), dp, inversion])
            if key in (None, 0, DEN):
                row = saved[midpoint(t)]
                compare(key, values, [float(row[k]) for k in ('rho', 's', 'pr', 'pe', 'slope')])
            if key is not None:
                widths.append([float(x.hi-x.lo) for x in state])
                table[key] = [[str(x.lo), str(x.hi)] for x in state]
        exterior = midpoint(I(*table[DEN][0]))
        sums = [radial(eos, exterior, n) for n in (64, 112)]
        checks = dict(digits=DIGITS, states=len(keys), max_width=list(map(max, zip(*widths))),
                      HEOS_gaps=list(map(max, zip(*errors))), quadrature=sums,
                      max_relative_gap=check_quadrature(sums))
        return dict(checks=checks, table=table)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    data = generate()
    with path.open('x') as stream:
        json.dump(data, stream, allow_nan=False)
        stream.write('\n')
    print(data['checks'])
