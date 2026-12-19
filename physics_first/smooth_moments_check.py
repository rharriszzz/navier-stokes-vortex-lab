"""R324. Compare isobaric translation with independent smooth predictions."""
import argparse
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from math import log2
from pathlib import Path

import numpy as np

from .isobar_moments import centered
from .smooth_isobar import DEN, DIGITS, GRIDS, P0, inputs, labels, midpoint
from .smooth_moments import (MOMENT_LIMIT, TORQUE_LIMIT, Table, W, audit,
                             check, coupled, moments)
from .water_translation import Isobar

REFERENCE = '7ea8486d3614936b2a68d94b1eaa41070fce239f658b86f3ed3497e88613337d'
SHAPES = {'ellipse': (24, 12), 'exchange': (12, 24), 'circle': (12, 12)}
SPEEDS = (D(1)/16, D(1)/32)


def deviation(interval, value):
    """Upper bound on distance from the displayed binary64 value."""
    difference = interval-D.from_float(float(value))
    return np.nextafter(float(max(abs(difference.lo), abs(difference.hi))), np.inf)


def precision(result, mass, faces, h, speeds):
    u, v = speeds
    estimates = [w*h*h*f[2] for w, f in zip(speeds, faces)]
    prediction = np.array([W(str(x)) for x in estimates])
    gap = check(np.subtract(result['error'], prediction), MOMENT_LIMIT, 'displacement sum')
    predicted_torque = v*estimates[0]-u*estimates[1]
    check(result['torque']-W(str(predicted_torque)), TORQUE_LIMIT, 'displacement torque')
    check(result['excess_mass']-W(str(midpoint(mass))), 1.e-16, 'excess mass')
    ex, ey = [w*h*h*f[3] for w, f in zip(speeds, faces)]
    boxes = ex, ey, v*ex-u*ey
    changes = [x-y for x, y in zip(boxes, [*estimates, predicted_torque])]
    state_bounds = [np.nextafter(float(max(abs(x.lo), abs(x.hi))), np.inf) for x in changes]
    values = [*result['error'], result['torque']]
    # Include the full audit tolerance even if observed arithmetic gaps are smaller.
    limits = (MOMENT_LIMIT, MOMENT_LIMIT, TORQUE_LIMIT)
    bounds = [deviation(x, value)+limit for x, value, limit in zip(boxes, values, limits)]
    mass_limit = deviation(mass, result['excess_mass'])+1.e-16
    speeds_bound = []
    for e, de, dv in zip(values, bounds, result['speed_error']):
        lower = result['excess_mass']-mass_limit
        if lower <= 0:
            raise ValueError('unresolved excess mass')
        speeds_bound.append((de+abs(dv)*mass_limit)/lower)
    return dict(face_counts=[f[4] for f in faces], sums=[f[2] for f in faces],
                sum_gap=gap, state_bounds=state_bounds, mass=mass_limit, integrated=bounds, speed_error=speeds_bound)


def leading(shape, h, speeds, integral):
    a, b = [x/1000 for x in SHAPES[shape]]
    c, mass = integral['coefficient'], a*b*integral['mass_per_ab']
    u, v = map(float, speeds)
    scale = c*float(h)**2
    x, y = u*scale*b/a, v*scale*a/b
    return dict(excess_mass=mass, error=[x, y], torque=u*v*scale*(b/a-a/b),
                speed_error=[x/mass, y/mass])


def grid(table, n, shape, integral):
    keys = labels(n, shape)
    h = D('.096')/n
    speeds = SPEEDS[::-1] if shape == 'exchange' else SPEEDS
    w = tuple(W(str(x)) for x in speeds)
    spacing = W(str(h))
    a = Isobar(*(col[keys] for col in table.values))
    exterior = table.values[:, DEN]
    mass = table.mass_box(keys, h)
    faces = [table.cuts(keys, j) for j in range(2)]
    row = dict(intervals=n, shape=shape, h=h, speeds=speeds,
               leading=leading(shape, h, speeds, integral))
    for paired, key in ((False, 'centered'), (True, 'coupled')):
        field = coupled(a, w, spacing, faces) if paired else centered(a, w, P0, spacing)
        checks = audit(a, field, exterior, w, spacing, paired)
        result = moments(a, field, exterior[0], w, spacing)
        if paired:
            row['bounds'] = precision(result, mass, faces, h, speeds)
        else:
            check(result['error'], MOMENT_LIMIT, 'centered motion')
        if not paired or shape == 'circle':
            check(result['torque'], TORQUE_LIMIT, 'torque cancellation')
        result['checks'] = checks
        row[key] = result
    return row


def symmetry(base, exchange):
    for rule in ('centered', 'coupled'):
        left, right = base[rule], exchange[rule]
        for key in ('momentum', 'first_rate', 'error'):
            check(np.subtract(left[key], right[key][::-1]), MOMENT_LIMIT, 'exchange '+key)
        check(left['torque']+right['torque'], TORQUE_LIMIT, 'exchange torque')
        check(left['checks']['pressure_peak']-right['checks']['pressure_peak'],
              1.e-5, 'exchange pressure')


def order(x, dx, y, dy):
    """Refuse a sign or order when either uncertainty interval includes zero."""
    a, b = abs(x), abs(y)
    if a <= dx or b <= dy:
        return None
    return dict(order=log2(a/b), low=log2((a-dx)/(b+dy)), high=log2((a+dx)/(b-dy)))


def signals(row):
    result = row['coupled']
    return [*result['error'], result['torque'], *result['speed_error']]


def bounds(row):
    return row['bounds']['integrated']+row['bounds']['speed_error']


def comparison(row, previous):
    lead = row['leading']
    expected = [*lead['error'], lead['torque'], *lead['speed_error']]
    values, limits = signals(row), bounds(row)
    diff = [x-y for x, y in zip(values, expected)]
    row['difference'] = diff
    row['relative_gap'] = [gap/y if y and abs(x) > dx else None
                           for x, dx, y, gap in zip(values, limits, expected, diff)]
    if previous:
        row['refinement'] = [order(*args) for args in zip(signals(previous), bounds(previous),
                                                          values, limits)]


def run(reference):
    inputs()
    raw = reference.read_bytes()
    if sha256(raw).hexdigest() != REFERENCE:
        raise ValueError('changed water reference')
    data = json.loads(raw)
    with localcontext() as ctx:
        ctx.prec = DIGITS
        table = Table(data['table'])
        rows, previous = [], {}
        for n in GRIDS:
            block = {}
            for shape in SHAPES:
                row = grid(table, n, shape, data['checks']['quadrature'][-1])
                comparison(row, previous.get(shape))
                block[shape] = row
                rows.append(row)
            symmetry(block['ellipse'], block['exchange'])
            previous = block
    finest = previous['ellipse']
    close = all(x is not None and abs(x) <= .05 for x in finest['relative_gap'][:3])
    return dict(reference_sha256=sha256(raw).hexdigest(), reference=data['checks'],
                finest_within_five_percent=bool(close), rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = run(args.reference)
    with args.output.open('x') as stream:
        json.dump(report, stream, default=float, allow_nan=False, indent=2)
        stream.write('\n')
