"""R305 static torque, angular momentum and convergence on a smooth water vortex."""
import argparse
import json
from math import log2
from pathlib import Path

from . import elliptic_torque as ellipse
from . import isolated_torque_check as previous
from .acoustic_initial_state import P0, T0
from .circular_transfer import A
from .disk_circulation_check import H
from .liquid_imex import Liquid

SPACINGS = (2*H, H, H/2)
ANGLES = (0., 22.5, -22.5, 45.)
ROUNDOFF = 1e-13
QUADRATURE = 1e-10


def residuals(row: dict, rho: float, h: float, weight: float, angle: float,
              reflected: dict | None = None) -> dict:
    """Dimensionless errors on the fixed physical scales in ELLIPTIC_TORQUE.md."""
    w, a = ellipse.PEAK, ellipse.MAJOR
    scale = rho*w*w*a*a
    exact = ellipse.angular_momentum(rho)
    torque = row['torque_rates']
    pred = row['prediction']
    errors = dict(
        divergence=row['divergence']*h/w,
        mass_rate=abs(row['mass_rate'])/(rho*w*a),
        momentum_rate=max(map(abs, row['momentum_rate']))/(rho*w*w*a),
        power=abs(row['power']['net'])/(rho*w**3*a),
        stream=abs(row['angular_momentum']-row['stream_moment'])/exact,
        origin=abs(torque-row['torque_shifted'])/scale,
        cuts=abs(torque-row['torque_cuts'])/scale,
        corner_sum=abs(torque-row['torque_corner_sum'])/scale,
        differences=abs(torque-pred['torque'])/scale)
    units = dict(mass=rho*w, continuity=rho*w/h, momentum=rho*w**2/h, work=rho*w**3/h)
    for key, value in row['local_errors'].items():
        errors[key] = value/units[key.split('_')[0]]
    for axis, term in [('yx', 'xx'), ('xy', 'yy')]:
        cut = row['cuts'][axis]
        expected = pred['common'] + rho*h*h*weight*pred[term]/2
        errors['links_'+axis] = abs(cut['short']+2*cut['long_once']-cut['total'])/scale
        errors['flux_'+axis] = abs(cut['total']-expected)/scale
    if not weight or angle in (0., 45.):
        errors['zero'] = abs(torque)/scale
    if reflected is not None:
        errors['opposite_torque'] = abs(torque+reflected['torque_rates'])/scale
        errors['same_moment'] = abs(row['angular_momentum']-reflected['angular_momentum'])/exact
    return errors


def run() -> dict:
    earlier = previous.run()
    report = dict(prerequisites=earlier['prerequisites'], R304=earlier['stop'], cases=[])
    if earlier['stop'] != 'static comparison complete':
        report['stop'] = 'R304 prerequisite failed'
        return report

    water = Liquid()
    rho = water.rho
    exact = ellipse.angular_momentum(rho)
    diffusion = water.mu/rho/A**2
    report.update(density_kg_m3=rho, viscosity_Pa_s=water.mu, pressure_Pa=P0, temperature_K=T0,
                  gaussian_width_m=A, diffusion_per_s=diffusion, half_side_m=ellipse.HALF_SIDE,
                  major_m=ellipse.MAJOR, minor_m=ellipse.MINOR, center_vorticity_per_s=ellipse.OMEGA,
                  stream_scale_m2_s=ellipse.C, peak_m_s=ellipse.PEAK, continuum_kg_m_s=exact,
                  torque_scale_N=rho*ellipse.PEAK**2*ellipse.MAJOR**2,
                  roundoff_limit=ROUNDOFF, quadrature_limit=QUADRATURE)
    coarser = {}
    for h in SPACINGS:
        positive = {}
        for angle in ANGLES:
            psi = ellipse.corners(h, angle)
            for name, fraction in previous.METHODS:
                weight = float(fraction)
                row = ellipse.measure(psi, rho, h, weight)
                report['cases'].append(row)
                row.update(h_m=h, centers_per_side=len(psi), angle_deg=angle, method=name,
                           weight=str(fraction))
                errors = row['scaled_errors'] = residuals(
                    row, rho, h, weight, angle, positive[name] if angle == -22.5 else None)
                quadrature = row['relative_moment_error'] = abs(row['angular_momentum']/exact-1)
                if not (quadrature < QUADRATURE and all(x < ROUNDOFF for x in errors.values())):
                    report['stop'] = f'{name} h={h} angle={angle} failed control'
                    return report
                if angle == 22.5:
                    positive[name] = row

                torque = row['torque_rates']
                rate = torque/row['angular_momentum']
                row.update(rate_per_s=rate, relative_to_diffusion=rate/diffusion)
                if weight and abs(angle) == 22.5:
                    leading = ellipse.leading_coefficient(rho, weight, angle)
                    row.update(limit_N_m2=leading, coefficient_N_m2=torque/h**2,
                               relative_coefficient_error=torque/h**2/leading-1)
                    if angle in coarser and torque and coarser[angle]:
                        row['order'] = log2(abs(coarser[angle]/torque))
                    coarser[angle] = torque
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
