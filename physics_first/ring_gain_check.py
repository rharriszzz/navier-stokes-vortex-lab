"""R380. Compare shared and separate velocity scale errors at ten 9 mm readings."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

import numpy as np

from .ring_gain import CORNERS, coefficients, decide, extremes
from .ring_gain_forward import check_side, discrepancy, net, verify_products
from .ring_gain_inputs import frozen, maps
from .ring_mixed import H, upper
from .ring_phase import AxisCuts
from .ring_radius import require
from .ring_thresholds import write_csv
from .ring_velocity_margins import Gain, outward


def corners(rims, parts, row, products, cache, model, b, g, values, tables) -> None:
    """Scale the actual maps and recover each corner through both integrators."""
    k, e, p = (F(float(row[key])) for key in ('factor', 'effect', 'pct'))
    scale = 100*k/e
    for (sx, sz), response in values.items():
        target = b*response
        diagonal = sx == sz
        identity = sx*b*(100+p) if diagonal else None
        if diagonal:
            # Independently scale the original estimate with the same K.
            old = F(float(row['estimate']))
            changed = 100*((1+sx*b)*old-e)/e
            discrepancy(changed-p, identity, 1e-8)
            discrepancy(target, identity, 1e-8)
        factor = np.array([float(1+sx*b), float(1+sz*b)])
        for (origin, method), (base, axis) in products.items():
            alt = method == 'independent'
            after = {}
            for side, patch in parts.items():
                o, grid = rims[side], patch.fine
                curve = o.alternate[origin] if alt else o.curves[origin, 'fine']
                after[side] = net(curve, grid, grid.u*factor, cache, independent=alt)
            delta = (F(after['facing'])-F(base['facing']))-(F(after['far'])-F(base['far']))
            linear = b*(sx*axis[0]+sz*axis[1])
            difference = discrepancy(delta, linear, 1e-8)
            observed = scale*delta
            error = upper(abs(observed-target))
            require(not b or F(error) <= F(g.error)*b, 'corner outside response sensitivity')
            tables['corners'].append(dict(case=row['case'], width_mm=row['width_mm'],
                model=model, origin=origin, method=method, sign_x=sx, sign_z=sz,
                ppm=b*1_000_000, facing=after['facing'], far=after['far'],
                flux_change=float(delta), linear_error=difference, points=float(observed),
                predicted=float(target), identity=float(identity) if diagonal else None,
                discrepancy=error, extreme=(response == g.value)-(response == -g.value)))


def compare(rims, scale, sample, row, cache, tables) -> None:
    meta = dict(release=row['release'], **sample.meta(), assumed_mm=H)
    parts, projected = maps(rims, sample, tables)
    checks, costs = {}, []
    for side, patch in parts.items():
        checks[side], cost = check_side(rims[side], patch, sample, row, tables, cache)
        costs.append(cost)
    products = verify_products(checks, projected, meta, tables)
    xy, error, record = coefficients(row, scale, *projected['peak', 'fine'], outward(*costs))
    tables['components'].append(dict(**meta, **record))
    for model in CORNERS:
        gain, values = extremes(model, xy)
        g = Gain(gain, error)
        b = decide(row, meta, model, g, tables)
        corners(rims, parts, row, products, cache, model, b, g, values, tables)
        print(sample.name, sample.width, model, tables['summary'][-1]['sufficient_ppm'], 'ppm')


def run(folder: Path) -> None:
    folder.mkdir()
    rims, scale, readings = frozen()
    tables, cache = defaultdict(list), AxisCuts()
    for sample, row in readings:
        compare(rims, scale, sample, row, cache, tables)
    expected = dict(nodes=20, forward=80, changes=80, uncertainty=20, products=80,
                    components=10, summary=20, conditions=40, corners=240)
    require({k: len(rows) for k, rows in tables.items()} == expected, 'R380 inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
