"""R323. Exact first moments, torque and isolated two-cell controls."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from . import isobar_budget_check as budget
from . import isobar_pair_check as prior
from .isobar_moments import arrays, audit, centered, measure
from .isobar_pair import assemble, transfer
from .pressure_work_check import P0, ROOT
from .water_translation import Isobar


INPUTS = {
    'r323/PLAN.md': 'bf99d28363aab72b5a515f05931183c9158fed6816e12c210bbfe5937a3b1e43',
    'r322/controls.json': '01ae8336eca58ede45573ba315a24ff6c405f896a8e0aa6b0354e0ce54cd6e62',
    '../../physics_first/isobar_pair.py': '0049eb1813f8583191563577a56ff6d4becdc7270e1264d87db87dbcf1c5bf86',
    '../../physics_first/isobar_pair_check.py': '7c6c573cb88e005cd31c076c6778984218592ad61095cbc612cdfe7e4ee077bd',
}
CASES = ('horizontal', 'translated', 'exchanged', 'reversed', 'reverse_u',
         'axial', 'single', 'uniform')
FACES = {'CA': (2, 0), 'AB': (0, 1), 'BC': (1, 2)}


def inputs():
    prior.inputs()
    for name, digest in INPUTS.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed input {name}')


def pattern(states, speeds, case):
    if case not in CASES:
        raise ValueError('unknown pattern')
    labels = np.full((14, 14), 2)
    if case != 'uniform':
        labels[6, 6] = 0
        if case != 'single':
            labels[6, 7] = 1
    u, v = speeds
    if case == 'translated':
        labels = np.roll(labels, (-2, 2), axis=(0, 1))
    elif case == 'exchanged':
        labels = labels.T
        u, v = v, u
    elif case == 'reversed':
        u, v = -u, -v
    elif case == 'reverse_u':
        u = -u
    elif case == 'axial':
        v = F(0)
    return Isobar(*(a[labels] for a in states)), (u, v)


def uncertainty(a, b, shift):
    """R322 independent input bounds, propagated through N / Δq."""
    er, es, rel = F('1e-8'), F('1e-6'), F('1e-8')
    eq = rel*(abs(a.slope)+abs(b.slope))/2
    dq = abs(a.slope-b.slope)
    if dq <= 2*eq:
        raise ValueError('unresolved slope gap')
    error = eq*abs(a.rho-b.rho)+2*er*(abs(a.slope+b.slope)/2+eq)
    error += sum(er*abs(p.energy/p.rho)+es*(p.rho+er) for p in (a, b))
    return (error+2*eq*abs(shift))/(dq-2*eq)


def displacements(states, degree):
    """Verify each pair against polynomial means or a separate secant slope."""
    shifts, bounds, gaps = {}, {}, {}
    for name, (i, j) in FACES.items():
        a, b = prior.point(states, i), prior.point(states, j)
        x, y = a.rho, b.rho
        d = transfer(a, b).mass-(x+y)/2
        if degree is not None:
            if d != (F(0) if degree < 3 else (x-y)**2/(6*(x+y))):
                raise ValueError('polynomial displacement')
        else:
            slope = (b.energy-a.energy)/(y-x)
            left, right = states.slope[i], states.slope[j]
            other = (y-x)*((right-slope)/(right-left)-F(1, 2))
            gaps[name] = abs(d-other)
            bounds[name] = uncertainty(a, b, d)
            if gaps[name] >= F('1e-9'):
                raise ValueError('independent isobar slope')
        shifts[name] = d
    return shifts, bounds, gaps


def directional(shifts, case):
    """Count unequal faces without using any measured flux arrays."""
    if case == 'uniform':
        return F(0), F(0)
    if case == 'single':
        return (2*shifts['CA'],)*2
    along = sum(shifts.values())
    across = 2*(shifts['CA']+shifts['BC'])
    return (across, along) if case == 'exchanged' else (along, across)


def check_seams(a, speeds, h, method, base):
    """Cross both seams and undo the roll before comparing to physical sites."""
    wrap = Isobar(*(np.roll(x, (7, 7), axis=(0, 1)) for x in a))
    rolled = method(wrap, speeds, P0, h)
    for b, r in zip(arrays(base), arrays(rolled), strict=True):
        if not np.array_equal(b, np.roll(r, (-7, -7), axis=(0, 1))):
            raise ValueError('wrap comparison')


def series(states, h, speeds, shifts, coupled):
    method = assemble if coupled else centered
    exterior = tuple(col[2] for col in states)
    result = {}
    for case in CASES:
        a, w = pattern(states, speeds, case)
        y = method(a, w, P0, h)
        audit(a, y, exterior, w, P0, h, coupled)
        m = measure(a.rho, y, exterior[0], w, h)
        if m != measure(a.rho, y, exterior[0], w, h, (7*h/3, -5*h/4)):
            raise ValueError('origin dependence')
        if case == 'horizontal':
            check_seams(a, w, h, method, y)
        dx, dy = directional(shifts, case) if coupled else (F(0), F(0))
        u, v = w
        if m.error != (h*h*u*dx, h*h*v*dy) or m.torque != h*h*u*v*(dx-dy):
            raise ValueError('unequal-face count')
        result[case] = m

    base = result['horizontal']
    if (result['translated'] != base or result['exchanged'].first_rate != base.first_rate[::-1]
            or result['exchanged'].torque != -base.torque
            or result['reversed'].first_rate != tuple(-x for x in base.first_rate)
            or result['reversed'].torque != base.torque
            or result['reverse_u'].torque != -base.torque
            or any(result[k].torque for k in ('single', 'axial', 'uniform'))):
        raise ValueError('orientation or cancellation')
    return {k: m._asdict() for k, m in result.items()}


def sensitivity(bounds, h, speeds, base):
    """Absolute bounds for the horizontal pattern. Cancel shared faces first."""
    sx, sy = directional(bounds, 'horizontal')
    u, v = speeds
    error = [h*h*abs(u)*sx, h*h*abs(v)*sy]
    # Each of AB, CA, BC has coefficient of magnitude one in Sx - Sy.
    torque = h*h*abs(u*v)*sum(bounds.values())
    resolved = [abs(x) > b for x, b in zip((*base['error'], base['torque']), (*error, torque))]
    return dict(error=error, torque=torque, resolved=resolved)


def study(states, degree=None):
    h, speeds = (F(1), (F(1), F(1, 2))) if degree else (F(1, 100), budget.SPEEDS)
    shifts, bounds, gaps = displacements(states, degree)
    control = series(states, h, speeds, shifts, False)
    coupled = series(states, h, speeds, shifts, True)
    data = dict(h=h, speeds=speeds, rho=states.rho.tolist(), shifts=shifts,
                sums=directional(shifts, 'horizontal'), centered=control, coupled=coupled)
    if not degree:
        data.update(shift_gap=gaps, shift_bounds=bounds,
                    sensitivity=sensitivity(bounds, h, speeds, coupled['horizontal']))
    return data


def run():
    inputs()
    exact = {name: study(budget.polynomial(i), i)
             for i, name in enumerate(('affine', 'quadratic', 'cubic'), 1)}
    states, _, checks = budget.water_states()
    water = study(states)
    water.update(checks=checks, phases=[128, 64, 0], pressure=P0)
    return dict(exact=json.loads(json.dumps(exact, default=prior.fraction_string)), water=water)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    path = parser.parse_args().output
    report = run()
    with path.open('x') as f:
        json.dump(report, f, indent=2, default=float, allow_nan=False)
        f.write('\n')
