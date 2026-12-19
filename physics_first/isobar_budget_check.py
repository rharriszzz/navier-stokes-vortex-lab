"""R321. Verify the periodic pressure constraint and the three-column water example."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import water_translation_check as prior
from .isobar_budget import constraint, sensitivity
from .water_isobar import reference
from .water_translation import Isobar, evaluate

INPUTS = {
    'r321/PLAN.md': 'b70ea8e5f3641dfa1f55c0853cb452da9ab025801bf4c68363a77d3cab4ca619',
    'r320/controls.json': 'efa2231598f261a388f3a24131730f270b85bd057ed4b75e13dfa316b04c7b93',
    'r320/isobar.csv': 'bd324c94dbae6f3470dbbf886429745b4b11f78e351d73d4e782999f3aa6e000',
    'r320/rates.npz': '6a0809e21e234ae90a4439824bc7bcf2797faa2ed3bc936c57a2b55a95da244b',
    '../../physics_first/water_translation.py': 'a2c6de4a3c976c13bf0a780983948631b8cc61ba7e16cb26926e1c9799971141',
    '../../physics_first/water_translation_check.py': 'a1b9e95c7648dee2e9864eb6523776378597a76116b335f821b8d8c36fa1321a',
    '../../physics_first/water_isobar.py': 'b5f48052a9b4a50aa58a6e2c52045902e4bee28a998365b405c3007948053754',
}
SPEEDS = (F(1, 16), F(1, 32))
ORIENTATION = {'ABC': 1, 'CBA': -1, 'BCA': 1, 'ABCB': 0, 'BBB': 0, 'negative_speed': -1}
ERROR = F(1, 10**8)


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((prior.ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def polynomial(degree: int) -> Isobar:
    """Manufactured p = p0 + I - G(rho), in algebraic units."""
    if degree not in (1, 2, 3):
        raise ValueError('expected affine, quadratic or cubic')
    rho = np.array([F(1), F(2), F(4)])
    s = 3+5/rho
    slope = 3+0*rho
    if degree > 1:
        s += rho**(degree-1)
        slope += degree*rho**(degree-1)
    return Isobar(rho, s, s-slope, rho, slope)


def water_states():
    """Read the decimals literally. Repeat HEOS flashes only at the three selected T."""
    with (prior.ROOT/'r320/isobar.csv').open() as file:
        table = list(csv.DictReader(file))
    rows = [table[i] for i in (128, 64, 0)]
    if [F(r['T']) for r in rows] != [F('291.15'), F('293.15'), F('295.15')]:
        raise ValueError('unexpected temperatures')
    states = Isobar(*(np.array([F(r[key]) for r in rows]) for key in Isobar._fields))
    # R320 reference(4) samples exactly hot, ambient and cold. Use the
    # independent binary flash slope s+p/rho-cp/alpha for the second sum.
    _, flash, audit, records = reference(4)
    for i, record in enumerate(reversed(records)):
        if any(a[i] != F(b) for a, b in zip(states, record[2:7])):
            raise ValueError('decimal state mismatch')
    other = Isobar(*(np.array([F(float(x)) for x in col[::-1]]) for col in flash))
    if (max(abs(states.rho-other.rho)) >= ERROR
            or max(abs(states.s-other.s)) >= F('1e-6')
            or any(max(abs(b/a-1)) >= ERROR for a, b in zip(states[2:], other[2:]))):
        raise ValueError('HEOS input discrepancy')
    return states, other, audit


def check_rates(c, result, a):
    """Use independent face deposits, kinetic storage and the R320 pressure rates."""
    audit = prior.balances(result)
    b = result.budget
    if (np.any(b.density_rate != c.mass) or b.kinetic.sum() or b.density_rate.sum()
            or not all(isinstance(x, F) for x in b.kinetic.flat)):
        raise ValueError('periodic mass or kinetic rate')
    # Check total kinetic rate locally from the four bordering mass changes.
    dr = c.mass
    u, v = (field[0, 0] for field in result.flow.velocity)
    n = len(dr)
    for i in range(n):
        dk = u*u*(dr[i-1]+2*dr[i]+dr[(i+1) % n])/8 + v*v*dr[i]/2
        if np.any(b.kinetic[:, i] != dk):
            raise ValueError('kinetic storage')
    for rates, total in zip(result.dp, result.total):
        if (np.any(np.sum(rates*c.weights, axis=1) != -c.defect)
                or np.any(total-b.kinetic != c.demand+rates*c.weights)):
            raise ValueError('weighted pressure constraint')
    # In the relaxation both equality cases must return conservative energy
    # and exactly the proposed pressure rates via the original EOS derivatives.
    for target in ((c.signed_peak,)*n, c.least_squares):
        internal = c.internal_rates(target)
        dp = a.pr*dr+a.pe*(internal-a.s*dr)/a.rho
        if sum(internal) or (b.kinetic+internal).sum() or np.any(dp != target):
            raise ValueError('relaxed energy budget')
    if sum(p*p for p in c.least_squares)*sum(w*w for w in c.weights) != c.defect**2:
        raise ValueError('RMS equality')
    return audit['seam']


def row(states, case):
    order = 'ABC' if case == 'negative_speed' else case
    indices = ['ABC'.index(k) for k in order]
    return Isobar(*(a[indices] for a in states))


def check_case(states, case, degree=None, rho0=None):
    a = row(states, case)
    n = len(a.rho)
    h = F(1) if degree else F(1, 10*n)
    speeds = (F(1), F(1, 2)) if degree else SPEEDS
    if case == 'negative_speed':
        speeds = tuple(-w for w in speeds)
    u = speeds[0]
    q = a.s-a.rho*a.pr/a.pe
    c = constraint(a.rho, q, a.pe, u, h)
    # Trapezoidal line integral in density, including last-to-first.
    jump = [a.rho[i]-a.rho[i-1] for i in range(n)]
    edge = [-u*(q[i-1]+q[i])*d/(2*h) for i, d in enumerate(jump)]
    if sum(edge) != c.defect:
        raise ValueError('edge identity')
    if degree:
        expected = -u*sum(d**3 for d in jump)/(2*h) if degree == 3 else 0
        if c.defect != expected or np.any(q != a.slope):
            raise ValueError('polynomial integral')
    grid = Isobar(*(np.tile(x, (n, 1)) for x in a))
    result = evaluate(grid, prior.P0, speeds, h)
    seam = check_rates(c, result, a)
    delta = F(7, 3) if degree else F(65536)
    shifted = evaluate(grid.shifted(delta), prior.P0, speeds, h)
    alt = constraint(a.rho, (a.s+delta)-a.rho*a.pr/a.pe, a.pe, u, h)
    if (alt.defect != c.defect or alt.least_squares != c.least_squares
            or np.any(np.array(shifted.dp) != result.dp)
            or np.any(np.array(shifted.total)-result.total != delta*result.budget.density_rate)):
        raise ValueError('energy datum')
    record = dict(h=h, mass=c.mass, kinetic=result.budget.kinetic[0].tolist(),
                  demand=c.demand, edge=edge, defect=c.defect, weights=c.weights,
                  signed_peak=c.signed_peak, least_squares=c.least_squares, rms=c.rms,
                  seam=seam)
    if not degree:
        record['solver'] = prior.production(result, rho0)
        record['power_per_depth'] = n*h*h*c.defect
    return c, record


def series(states, degree=None, rho0=None):
    results = {case: check_case(states, case, degree, rho0) for case in ORIENTATION}
    base = results['ABC'][0]
    for case, sign in ORIENTATION.items():
        c = results[case][0]
        if (c.defect != sign*base.defect or c.signed_peak != sign*base.signed_peak
                or c.rms != abs(sign)*base.rms or (case == 'BBB' and any(c.mass))):
            raise ValueError(f'symmetry {case}')
    if degree == 3 and base.defect != 9:
        raise ValueError('cubic example')
    return {case: data for case, (_, data) in results.items()}


def compare(cases, states, limit):
    """Check the bounds using independently obtained isobar slopes."""
    peak_gap = rms_gap = 0.
    for case, data in cases.items():
        a = row(states, case)
        u = -SPEEDS[0] if case == 'negative_speed' else SPEEDS[0]
        other = constraint(a.rho, a.slope, a.pe, u, data['h'])
        peak_gap = max(peak_gap, float(abs(other.signed_peak-data['signed_peak'])))
        rms_gap = max(rms_gap, abs(other.rms-data['rms']))
    if max(peak_gap, rms_gap) >= limit:
        raise ValueError('independent water bounds')
    return dict(signed_peak=peak_gap, rms=rms_gap)


def run():
    inputs()
    exact = {name: series(polynomial(i), i) for i, name in
             enumerate(('affine', 'quadratic', 'cubic'), start=1)}
    a, flash, audit = water_states()
    cases = series(a, rho0=float(audit['rho0']))
    audit['isobar_gap'] = compare(cases, a, 1.e-6)
    audit['flash_gap'] = compare(cases, flash, .2)
    q = a.s-a.rho*a.pr/a.pe
    bounds = sensitivity(a.rho, q, a.pe, SPEEDS[0], cases['ABC']['h'], ERROR, ERROR)
    if min(bounds['peak_lower'], bounds['rms_lower']) <= .2:
        raise ValueError('unresolved water budget')
    water = dict(pressure=prior.P0, speeds=SPEEDS, phases=[128, 64, 0], slope=q.tolist(),
                 cases=cases, sensitivity=bounds, checks=audit)
    # Keep exact polynomial certificates as strings. Only the water results
    # need conversion to floating point for display.
    exact = json.loads(json.dumps(exact, default=prior.fraction_string, allow_nan=False))
    return dict(exact=exact, water=water)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    report = run()
    with path.open('x') as f:
        json.dump(report, f, indent=2, default=float, allow_nan=False)
        f.write('\n')
