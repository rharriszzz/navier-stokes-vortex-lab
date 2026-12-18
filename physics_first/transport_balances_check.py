"""R313 controls for integrated kinetic work and torque. No time stepping."""
import argparse
from hashlib import sha256
import json
from math import log2, pi, radians, sin
from pathlib import Path

import numpy as np

from . import elliptic_torque as ellipse
from . import transport_balances as op
from .elliptic_torque_check import ANGLES, QUADRATURE, ROUNDOFF, SPACINGS
from .elliptic_transport_check import COMPLETE, ROOT
from .transport_moments import ORDER_MIN, RELATIVE_MAX, SIZES, WEIGHTS

INPUTS = {
    'r305/controls.json': '970127e0bfba78297a3403aacd8ef99a8d7aff704598a0bb7d8386ff0ced5907',
    'r312/controls.json': '8380542721f1dec29c94d62508e8102ba120b5ed4889981dfc4b32471f042966',
    'r312/terms.npz': '3890413d5a3580976c707622875453749e2b3e44a3d891ea433631c9a1327c6f',
}
# Multiples of the R305 two-interval limit, indexed by the R312 terms.
TORQUE = dict(averaging=-.5, interpolation=1.5, short=-1., long=1.,
              curvature=2., covariance=-1., R301=0., R302=1.)


def prerequisites(root):
    for name, digest in INPUTS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed prerequisite {name}')
    base, prior = [json.loads((root/f'r{i}/controls.json').read_text()) for i in (305, 312)]
    if (base['stop'] != COMPLETE or prior['stop'] != COMPLETE
            or np.finfo(np.longdouble).nmant+1 < prior['wide_bits']
            or base['density_kg_m3'] != prior['density_kg_m3']):
        raise ValueError('incomplete prerequisite or incompatible density or precision')
    return base['density_kg_m3'], {(r['h_m'], r['angle_deg'], r['method']): r for r in base['cases']}


def check(errors, name, residual, scale=1., limit=ROUNDOFF):
    worst = np.max(np.abs(residual)/scale)
    if not worst < limit:
        raise ValueError(f'{name} residual {worst} reaches {limit}')
    errors[name] = max(errors.get(name, 0.), float(worst))


def balances(row, wide, scale, checks):
    """Check differences independently of the input to the leading predictor."""
    for key in row:
        check(checks, 'precision', row[key]-wide[key], scale)
    for data in (row, wide):
        for method, _ in WEIGHTS:
            grid = data[method+'_grid']
            error = data[method+'_error']
            density = data[method+'_density']
            remainder = data[method+'_remainder']
            check(checks, 'density', density, scale)
            check(checks, 'net_force_power', grid[:3], scale[:3])
            check(checks, 'signed_budget', grid-data['sample']-error-density, scale)
            check(checks, 'signed_budget', error-data[method]-remainder, scale)
        check(checks, 'reduction', data['R302']-data['curvature']-data['covariance'], scale)
        check(checks, 'reduction', data['R301']+data['long']-data['R302'], scale)
        check(checks, 'reduction', data['R301']-data['averaging']
              -data['interpolation']-data['short'], scale)


def serial(row):
    return {k: list(map(float, v)) for k, v in row.items()}


def work_cases(report):
    previous = {}
    for n in SIZES:
        for case, sign in (('triad', 1), ('reverse', -1), ('shear', 0)):
            point, row, info = op.periodic(n, case)
            other, wide, repeat = op.periodic(n, case, np.longdouble)
            errors = {}
            balances(row, wide, np.ones(3), errors)
            for field in point:
                check(errors, 'point_precision', point[field]-other[field])
                target = sign*dict(averaging=-45/128, short=45/128).get(field, 0.)
                for data in (point, other):
                    check(errors, 'point', data[field]-[0, 0, target])
            for data, stats in ((row, info), (wide, repeat)):
                eps = np.finfo(type(stats['h'])).eps
                check(errors, 'divergence', stats['divergence'], 1., 64*n*eps)
                check(errors, 'spectral', data['sample'][2]-stats['spectral'])
                for values in data.values():
                    check(errors, 'force', values[:2])
                if not sign:
                    check(errors, 'shear', stats['reduced_max'])
                    for values in data.values():
                        check(errors, 'shear', values[2])
                elif data['sample'][2]*sign >= 0:
                    raise ValueError('wrong sign for exact sampling')
            if sign == 1:
                forward = row
            if sign == -1:
                for k in row:
                    check(errors, 'reversal', row[k]-forward[k]*[1, 1, -1])
            h, sample = info['h'], row['sample'][2]
            result = dict(n=n, case=case, h=h, divergence=float(info['divergence']),
                          spectral=float(info['spectral']), point=serial(point),
                          stored=serial(row), checks=errors)
            if sign:
                result['coefficient'] = sample/h**4
                if n != SIZES[0]:
                    result['order'] = log2(abs(previous[case]/sample))
                    if not result['order'] > ORDER_MIN:
                        raise ValueError('sampling work order')
                previous[case] = sample
                if n == SIZES[-1]:
                    check(errors, 'relative_quartic', result['coefficient']/(-sign*5/16)-1,
                          1., RELATIVE_MAX)
            report['periodic'].append(result)


def scales(rho):
    a, w = ellipse.MAJOR, ellipse.PEAK
    return rho*w**2*a*np.array([1., 1., w, a])


def averaging_work(rho, angle):
    """ρD/24 from the angular average and exact radial integral of the Hessian cubic."""
    a, b = ellipse.MAJOR, ellipse.MINOR
    geometry = (a**-2-b**-2)**2*(a**-2+b**-2)
    radial = (16*ellipse.C)**3*7/380
    return rho*pi*a*b*sin(4*radians(angle))*geometry*radial/(8*24)


def continuum(report, rho):
    units = scales(rho)/ellipse.MAJOR**2
    references = {}
    for angle in ANGLES:
        point = op.disk(angle, rho)
        wide = op.disk(angle, rho, np.longdouble)
        limit = ellipse.leading_coefficient(rho, -1/6, angle) if abs(angle) == 22.5 else 0.
        errors = {}
        work = averaging_work(rho, angle)
        for term, ratio in TORQUE.items():
            sign = dict(averaging=1, short=-1).get(term, 0)
            expected = [0, 0, sign*work, ratio*limit]
            check(errors, 'precision', point[term]-wide[term], units)
            for data in (point, wide):
                check(errors, 'quadrature', data[term]-expected, units, QUADRATURE)
        references[angle] = point
        report['integrals'].append(dict(angle_deg=angle, limit_N_m2=limit,
                                        averaging_work=work, coefficients=serial(point), checks=errors))
    return references


def torque_cases(report, rho, archive, references):
    scale = scales(rho)
    previous = {}
    for h in SPACINGS:
        for angle in ANGLES:
            row, info = op.compact(h, angle, rho)
            wide, repeat = op.compact(h, angle, rho, np.longdouble)
            errors = {}
            balances(row, wide, scale, errors)
            for data, stats in ((row, info), (wide, repeat)):
                check(errors, 'velocity', stats['velocity_error'], ellipse.PEAK, QUADRATURE)
                check(errors, 'divergence', stats['divergence'], ellipse.PEAK/h)
                check(errors, 'sampling_force_moment', data['sample'][[0, 1, 3]],
                      scale[[0, 1, 3]], QUADRATURE)
                for key in op.TERMS:
                    check(errors, 'face_quadrature',
                          data[key][3]/h**2-references[angle][key][3],
                          scale[3]/ellipse.MAJOR**2, QUADRATURE)
                    check(errors, 'leading_force', data[key][:2], scale[:2], QUADRATURE)
                for method, _ in WEIGHTS:
                    old = archive[h, angle, method]
                    values = data[method+'_grid']
                    check(errors, 'R305', values-[*old['momentum_rate'], old['power']['net'],
                                                 old['torque_rates']], scale)
                    if method == 'R301' or angle in (0., 45.):
                        check(errors, 'symmetry_zero', values[3], scale[3])
            if angle == 22.5:
                positive = row
            if angle == -22.5:
                # Reflection with velocity reversal preserves the spin direction.
                for key in row:
                    check(errors, 'reflection', row[key]-positive[key]*[1, -1, -1, -1], scale)
            if angle in (0., 45.):
                for values in row.values():
                    check(errors, 'symmetry_zero', values[3], scale[3])
            case = dict(h_m=h, angle_deg=angle, velocity_error_m_s=float(info['velocity_error']),
                        divergence_per_s=float(info['divergence']), stored=serial(row), checks=errors)
            if abs(angle) == 22.5:
                case['coefficient_N_m2'] = row['R302_grid'][3]/h**2
                case['rate_per_s'] = row['R302_grid'][3]/archive[h, angle, 'R302']['angular_momentum']
                if angle in previous:
                    case['orders'] = {k: log2(abs(previous[angle][k][3]/row[k][3]))
                                      for k in ('R302_grid', 'R302_error', 'R302_remainder')}
                previous[angle] = row
            report['ellipse'].append(case)


def run(root=ROOT):
    report = dict(inputs=INPUTS, wide_bits=np.finfo(np.longdouble).nmant+1,
                  roundoff_limit=ROUNDOFF, quadrature_limit=QUADRATURE,
                  periodic=[], integrals=[], ellipse=[])
    try:
        rho, archive = prerequisites(root)
        report['density_kg_m3'] = rho
        work_cases(report)
        references = continuum(report, rho)
        torque_cases(report, rho, archive, references)
    except (OSError, ValueError) as error:
        report['stop'] = f'failed control: {error}'
        return report
    report['stop'] = COMPLETE
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True)
    result = run()
    (output/'controls.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(result['stop'])
    if result['stop'] != COMPLETE:
        raise SystemExit(1)
