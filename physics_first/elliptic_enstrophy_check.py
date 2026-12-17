"""R306 compare spurious transport and physical dissipation on the R305 ellipse."""
import argparse
import json
from math import log2
from pathlib import Path

from . import elliptic_enstrophy as budget
from . import elliptic_torque as ellipse
from . import elliptic_torque_check as previous
from .isolated_torque_check import METHODS

ROUNDOFF = 1e-13


def reference(nu: float) -> dict:
    z, visc = budget.continuum(nu)
    q = budget.quadrature(nu)
    circulation = ellipse.MAJOR*ellipse.PEAK
    adv = z*ellipse.OMEGA
    scales = dict(z=z, advection=adv, viscous=-visc, circulation=circulation,
                  circulation_advection=circulation*ellipse.OMEGA,
                  circulation_viscous=nu*ellipse.OMEGA)
    errors = dict(z=abs(q['z']/z-1), circulation=abs(q['circulation'])/circulation,
                  advection=abs(q['advection'])/adv, viscous=abs(q['viscous']/visc-1),
                  dissipation=abs(q['dissipation']/visc-1))
    return dict(z=z, viscous=visc, rate_per_s=visc/z, scales=scales,
                quadrature=q, scaled_errors=errors)


def residuals(row: dict, scales: dict, angle: float, reflected: dict | None) -> dict:
    """Use absolute errors on fixed scales even for symmetry zeros."""
    errors = {key: abs(row[key])/scales[key] for key in
              ('circulation', 'circulation_advection', 'circulation_viscous')}
    errors['dissipation'] = abs(row['viscous']-row['dissipation'])/scales['viscous']
    for key in ('advection', 'viscous', 'total'):
        scale = scales['advection' if key == 'total' else key]
        errors['scalar_'+key] = abs(row[key]-row['scalar'][key])/scale
    if angle in (0., 45.):
        errors['symmetry'] = abs(row['advection'])/scales['advection']
    if reflected is not None:
        for key, sign in [('z', 1), ('viscous', 1), ('advection', -1)]:
            errors['reflection_'+key] = abs(row[key]-sign*reflected[key])/scales[key]
    return errors


def compare(row: dict, exact: dict, coarse: dict | None) -> None:
    """Distinguish the loss error from the error in the rate per measured Z."""
    row['relative_z_bias'] = row['z']/exact['z']-1
    row['rate_per_s'] = {key: row[key]/row['z'] for key in ('advection', 'viscous', 'total')}
    row['relative_errors'] = dict(
        advection=row['advection']/abs(exact['viscous']),
        viscous=(row['viscous']-exact['viscous'])/abs(exact['viscous']),
        total=(row['total']-exact['viscous'])/abs(exact['viscous']),
        fractional=(row['rate_per_s']['total']-exact['rate_per_s'])/abs(exact['rate_per_s']))
    if coarse is not None:
        order = row['order'] = dict(z=log2(abs(coarse['relative_z_bias']/row['relative_z_bias'])))
        for key, error in row['relative_errors'].items():
            if key == 'advection' and row['angle_deg'] in (0., 45.):
                continue
            before = coarse['relative_errors'][key]
            if before and error:
                order[key] = log2(abs(before/error))


def run() -> dict:
    prior = previous.run()
    report = dict(prerequisites=prior['prerequisites'], R304=prior['R304'],
                  R305=prior['stop'], roundoff_limit=ROUNDOFF, cases=[])
    if prior['stop'] != 'static comparison complete':
        report['stop'] = 'R305 prerequisite failed'
        return report

    rho = prior['density_kg_m3']
    nu = prior['viscosity_Pa_s']/rho
    exact = reference(nu)
    report.update(density_kg_m3=rho, nu_m2_s=nu, pressure_Pa=prior['pressure_Pa'],
                  temperature_K=prior['temperature_K'], continuum=exact)
    if not (exact['z'] > 0 and exact['viscous'] < 0
            and all(x < ROUNDOFF for x in exact['scaled_errors'].values())):
        report['stop'] = 'continuum reference failed'
        return report

    coarser = {}
    for h in previous.SPACINGS:
        positive = {}
        for angle in previous.ANGLES:
            psi = ellipse.corners(h, angle)
            for method, fraction in METHODS:
                row = budget.measure(psi, rho, nu, h, float(fraction))
                report['cases'].append(row)
                row.update(h_m=h, angle_deg=angle, method=method, weight=str(fraction),
                           total=row['advection']+row['viscous'])
                errors = row['scaled_errors'] = residuals(
                    row, exact['scales'], angle, positive[method] if angle == -22.5 else None)
                if not (row['z'] > 0 and row['viscous'] < 0
                        and all(x < ROUNDOFF for x in errors.values())):
                    report['stop'] = f'{method} h={h} angle={angle} failed control'
                    return report
                if angle == 22.5:
                    positive[method] = row
                compare(row, exact, coarser.get((method, angle)))
                coarser[method, angle] = row
    report['stop'] = 'static comparison complete'
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = run()
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(result['stop'])
    if result['stop'] != 'static comparison complete':
        raise SystemExit(1)
