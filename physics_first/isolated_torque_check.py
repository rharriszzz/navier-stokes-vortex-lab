"""R304 static comparison of angular momentum for two isolated inputs."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

import numpy as np

from . import flux_work_check
from .disk_circulation import Edges
from .flux_work import TWO_INTERVAL
from .isolated_torque import budget, reflect_x, sparse, stream

SHAPE = (13, 15)
H = RHO = F(1)
METHODS = [('R301', F(0)), ('R302', TWO_INTERVAL)]


def examples() -> dict[str, Edges]:
    psi, u, v = np.full((3, *SHAPE), F(0))
    psi[5, 5], psi[6, 7] = F(1), F(2)
    u[5, 5], v[5, 5], v[5, 7] = F(1), F(1), F(2)
    return dict(stream=stream(psi, H), general=Edges(u, v))


def checks(row: dict, weight: F, solenoidal: bool) -> dict:
    """The general fixture must exercise nonzero density work as well as divergence."""
    pred = row['prediction']
    cuts = row['cuts']
    torque = row['torque_rates']
    return dict(
        divergence=(row['divergence'] == 0) == solenoidal,
        linear=row['mass_rate'] == 0 and not any(row['momentum_rate']),
        power=row['power']['net'] == 0 and (row['power']['density'] == 0) == solenoidal,
        local=not any(row['local_errors'].values()),
        origin=torque == row['torque_shifted'],
        links=all(c['short']+2*c['long_once'] == c['total'] for c in cuts.values()),
        components=all(cuts[k]['total'] == pred['common']+RHO*H**2*weight*pred[d]/2
                       for k, d in [('yx', 'xx'), ('xy', 'yy')]),
        moment=torque == row['torque_cuts'] == pred['torque']
               == sum(t for _, _, t in row['torque_by_corner']),
        baseline=bool(weight) or not row['torque_by_corner'])


def run() -> dict:
    report = dict(shape_yx=SHAPE, h=H, rho=RHO, prerequisites={}, cases={})
    for name, weight in METHODS:
        control = flux_work_check.run(weight)
        report['prerequisites'][name] = dict(gates=control['gates'], stop=control['stop'])
        if not all(control['gates'].values()) or control['stop'] != 'static comparison complete':
            report['stop'] = name+' failed'
            return report

    for name, e in examples().items():
        case = report['cases'][name] = {}
        for orientation, field in [('original', e), ('reflected', reflect_x(e))]:
            data = case[orientation] = dict(u=sparse(field.x), v=sparse(field.y))
            for method, weight in METHODS:
                row = data[method] = budget(field, RHO, H, weight)
                row['weight'] = weight
                gates = row['gates'] = checks(row, weight, name == 'stream')
                if orientation == 'reflected':
                    original = case['original'][method]
                    gates['reflection'] = row['torque_rates'] == -original['torque_rates']
                if not all(gates.values()):
                    report['stop'] = f'{name} {orientation} {method} failed control'
                    return report
    report['stop'] = 'static comparison complete'
    return report


def fraction_string(value: F) -> str:
    if not isinstance(value, F):
        raise TypeError(f'unexpected result type {type(value)}')
    return str(value)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    results = run()
    args.output.write_text(json.dumps(results, indent=2, default=fraction_string, allow_nan=False)+'\n')
    print(results['stop'])
    if results['stop'] != 'static comparison complete':
        raise SystemExit(1)
