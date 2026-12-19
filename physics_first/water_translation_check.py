"""R320. Verify transport and thermodynamics, then measure pressure drift."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from . import liquid_imex_2d as solver
from .cell_energy_check import gap, norms
from .disk_circulation import Edges
from .flux_work import face_means
from .isolated_torque_check import fraction_string
from .pressure_work_check import P0, ROOT, excess, receipts
from .water_isobar import WIDE, field, reference
from .water_translation import Isobar, departures, evaluate

INPUTS = {
    'r320/PLAN.md': '615d33f5c57b9c5b4a5ec34c00d6558433f32bf178479e0f9d13ddfe7ea15ae2',
    'r319/controls.json': 'ada1651f821f444d37faeda8aa050d7c97fd97ab4a52618b7981bee3b0dc08e3',
    'r319/sources.npz': 'a32e6a9f63f896404c08b3b756ec5a8624ee9e49b5aa30e6569c60f3a862d76b',
    '../../physics_first/pressure_work.py': '5f6901d7093201edadb6da2ffb5b1147e6e85728fa4df0ff679d27e41c629d64',
    '../../physics_first/liquid_helmholtz_check.py': 'baf10a8fe52fd15ef2918e96e8bfce2191707abbd5512ba0b6fb95e4670797cd',
    '../../physics_first/liquid_imex.py': '8cbaf9b54d5f84da17d5f6b97c16dd8ab838e695ebf26b040178eaf6be3142e8',
    '../../physics_first/liquid_imex_2d.py': '7e2edca92490cb36682fac3c36de52ab3c644bb474fff4bca394ce2732222e9d',
    '../../physics_first/flux_work.py': 'b5c6afc040079692cc6e53cca07354de93a622d72d4e1c9cc72e37049ff8c81f',
    '../../physics_first/cell_energy.py': 'e5ce2df265326adcd97fc9ffd6c09b2354fec94707f3d96345f4f01f102ae2e1',
}
SPEEDS = (1/16, 1/32)
FLOOR, PRESSURE_FLOOR = 1.e-6, 1.e-9


def inputs():
    for path, digest in INPUTS.items():
        if sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {path}')


def seam(cuts):
    """Net incoming flux times h would give power on the 2 x 2 wrap patch."""
    x, y = cuts
    return (x[[-1, 0], -2]-x[[-1, 0], 0]+y[-2, [-1, 0]]-y[0, [-1, 0]]).sum()


def balances(result):
    """Verify shared cuts and storage, exactly for the rational controls."""
    flow, b, total, _ = result
    r, s, p, u, h = flow
    exact = r.dtype == object
    errors, means, patch = {}, {}, {}

    def check(key, difference, cuts):
        scale = max(1, np.max(np.abs(cuts)))/h
        if exact and np.any(difference):
            raise ValueError(f'exact {key}')
        errors[key] = gap(difference, 0, 1.e-12, float(scale))

    def conserved(key, rate, cuts):
        check(key+'_local', rate-receipts(cuts, h), cuts)
        check(key+'_global', rate.mean(), cuts)
        block = rate[np.ix_([-1, 0], [-1, 0])].sum()
        check(key+'_seam', block-seam(cuts)/h, cuts)
        means[key] = float(rate.mean())
        patch[key] = float(h*h*block)

    conserved('mass', b.density_rate, b.mass)
    for i, (w, dm, dr) in enumerate(zip(u, b.momentum_rate, face_means(b.density_rate))):
        cuts = Edges(*(w*face_means(m)[i] for m in b.mass))
        conserved('momentum_'+str(i), dm, cuts)
        check('velocity_'+str(i), dm-w*dr, cuts)
        check('dual_'+str(i), b.dual_error[i], b.mass)
    conserved('kinetic', b.kinetic, b.kinetic_flux)
    # Form all three face fluxes independently of the incoming total powers.
    adv = Edges(*(m*v for m, v in zip(b.mass, face_means(s))))
    volume = Edges(*(w*v for w, v in zip(u, face_means(r*s))))
    pressure = Edges(*(w*p for w in u))
    old = Edges(*(m*v for m, v in zip(b.mass, face_means(p/r))))
    for key, rate, trans, work in zip(total._fields, total,
                                      (adv, adv, volume), (old, pressure, pressure)):
        conserved(key, rate, b.kinetic_flux+trans+work)
        extra = receipts(excess(flow), h) if key == 'original' else 0
        check(key+'_work', rate-b.kinetic-receipts(trans, h)-extra, pressure)
    check('compression', b.compression, pressure)
    return dict(scaled=errors, means=means, seam=patch)


def production(result, rho0):
    """Check binary64 R294 mass, momentum and energy with prescribed pi=0."""
    flow, b, total, _ = result
    rho, s, u, v = (a.astype(float) for a in (flow.density, flow.shifted, *flow.velocity))
    h = float(flow.h)
    water = SimpleNamespace(rho=rho0, mu=0., k=0.,
                            thermo=lambda r, e: (np.zeros_like(r), np.zeros_like(r)))
    dr = rho-rho0
    mx, my = u*(rho0+solver.forward_mean(dr, 1)), v*(rho0+solver.forward_mean(dr, 0))
    _, _, kinetic = solver.kinetic(water, (dr, mx, my, None))
    state = np.stack((dr, mx, my, rho*s+kinetic))
    slow = solver.slow(water, state, h, h)
    cx, cy = (c.astype(float) for c in b.kinetic_flux)
    flux = solver.fluxes(slow._replace(work_x=cx, work_y=cy), slow.pressure, mx, my)
    rates = -solver.divergence(*flux, h, h)
    errors = []
    for i, rate in enumerate((b.density_rate, *b.momentum_rate, total.original)):
        scale = max(1., np.max(np.abs([f[i] for f in flux])))/h
        errors.append(gap(rates[i], rate, 1.e-12, scale))
    for rule, rate in zip(('specific', 'volume'), total[1:]):
        cuts = []
        for c, w, m, axis in ((cx, u, mx, 1), (cy, v, my, 0)):
            adv = (m*solver.forward_mean(s, axis) if rule == 'specific'
                   else w*solver.forward_mean(rho*s, axis))
            cuts.append(c+adv+w*P0)
        errors.append(gap(-solver.divergence(*cuts, h, h), rate, 1.e-12,
                          max(1., np.max(np.abs(cuts)))/h))
    return max(errors)


def manufactured(c, uniform=False):
    """p = p0 + I - (3 rho + 5 + c rho²), in algebraic units."""
    y, x = np.indices((5, 7))
    r = F(1)+((x*x+3*y+2*x*y) % 11)*F(1, 6)
    if uniform:
        r[:] = F(2)
    s = 3+5/r+c*r
    slope = 3+2*c*r
    return Isobar(r, s, s-slope, r, slope)


def exact_checks():
    data = {}
    speeds, h = (F(1), F(-1, 4)), F(1, 2)
    for name, c in (('affine', F(0)), ('quadratic', F(2)), ('uniform', F(2))):
        a = manufactured(c, name == 'uniform')
        result = evaluate(a, P0, speeds, h)
        report = balances(result)
        terms = departures(a, P0, speeds, h)
        predicted = terms.rates()
        dr = result.budget.density_rate
        shifted = evaluate(a.shifted(F(7, 3)), P0, speeds, h)
        reverse = evaluate(a, P0, tuple(-w for w in speeds), h)
        for i, dp in enumerate(result.dp):
            if (np.any(dp != predicted[i]) or np.any(dp != -reverse.dp[i])
                    or np.any(dp != shifted.dp[i])
                    or np.any(shifted.total[i]-result.total[i] != F(7, 3)*dr)):
                raise ValueError(f'exact pressure {name}')
        # The tangent remainder on each side must be c times the squared jump.
        expected = sum(w*c*((np.roll(a.rho, 1, ax)-a.rho)**2
                            -(np.roll(a.rho, -1, ax)-a.rho)**2)/(2*h)
                       for w, ax in zip(speeds, (1, 0)))
        if (np.any(expected != result.dp.volume)
                or bool(np.any(expected)) != (name == 'quadratic')
                or (name == 'uniform' and np.any(result.dp))):
            raise ValueError('exact curvature')
        data[name] = dict(cells=dr.size, origin={k: v[0, 0] for k, v in result.dp._asdict().items()},
                          peak={k: abs(v).max() for k, v in terms._asdict().items()},
                          seam=report['seam'])
    return data


def measure(a, binary, h, rho0, previous):
    result = evaluate(a, P0, SPEEDS, h)
    checks = balances(result)
    checks['solver'] = production(result, rho0)
    terms = departures(a, P0, SPEEDS, h)
    predicted = terms.rates()
    checks['tangent'] = max(gap(dp, ref, FLOOR) for dp, ref in zip(result.dp, predicted))
    checks['pressure_difference'] = gap(result.dp.original-result.dp.specific, terms.pressure, FLOOR)
    reverse = evaluate(a, P0, tuple(-w for w in SPEEDS), h).dp
    checks['reversal'] = max(gap(dp, -rev, FLOOR) for dp, rev in zip(result.dp, reverse))
    shifted = evaluate(a.shifted(65536), P0, SPEEDS, h).dp
    checks['datum'] = max(gap(dp, alt, FLOOR) for dp, alt in zip(result.dp, shifted))
    uniform = Isobar(*(np.full((5, 7), v[0, 0]) for v in a))
    still = evaluate(uniform, P0, SPEEDS, h)
    if np.any(still.dp) or np.any(still.budget.density_rate) or np.any(still.budget.momentum_rate):
        raise ValueError('constant water state')
    binary_rates = evaluate(binary, P0, SPEEDS, float(h)).dp
    checks['flash'] = max(gap(dp, alt, .2) for dp, alt in zip(result.dp, binary_rates))
    checks['flash_pressure_term'] = gap(terms.pressure, departures(
        binary, P0, SPEEDS, float(h)).pressure, PRESSURE_FLOOR)
    fields = {**result.dp._asdict(), 'interpolation': terms.interpolation, 'pressure': terms.pressure}
    stats = {}
    for key, v in fields.items():
        limit = PRESSURE_FLOOR if key == 'pressure' else FLOOR
        stats[key] = dict(min=float(v.min()), max=float(v.max()), mean=float(v.mean()),
                          unresolved=int((abs(v) <= limit).sum()), **norms(v, previous.get(key)))
    return stats, checks, fields


def run():
    inputs()
    report = dict(exact=exact_checks(), grids=[], speed=SPEEDS, pressure=P0,
                  floor=FLOOR, pressure_term_floor=PRESSURE_FLOOR)
    table, flash, report['water'], records = reference(256)
    archive, prior = {}, {}
    for n in (64, 128, 256):
        h = WIDE('0.1')/n
        stats, checks, fields = measure(field(table, n), field(flash, n), h,
                                        float(report['water']['rho0']), prior)
        report['grids'].append(dict(n=n, h=float(h), rates=stats, checks=checks))
        prior = stats
        for name, v in fields.items():
            archive[f'{name}_{n}'] = v.astype(float)
    return report, archive, records


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    folder = parser.parse_args().output
    folder.mkdir()
    report, arrays, records = run()
    with (folder/'isobar.csv').open('x', newline='') as output:
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(('phase', 'T', *Isobar._fields, 'midpoint_Pa'))
        writer.writerows(records)
    with (folder/'controls.json').open('x') as output:
        json.dump(report, output, indent=2, default=fraction_string, allow_nan=False)
        output.write('\n')
    np.savez_compressed(folder/'rates.npz', **arrays)
