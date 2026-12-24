"""Separate finite footprints from interpolation at the three recorded gaps."""
import argparse
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_map
from .ring_average import (ANGLES, HALF, WINDOWS, SquareSource, area, leading, line,
                           release_patches, square_rule)
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import GAPS, SHIFT, TAU, TrigRim, planar_velocity
from .ring_map_check import AXES, SETTINGS, saved_interval
from .ring_mixed import FLOOR, ORDER, WIDTH
from .ring_offsets_check import add, fixed
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines, references
from .ring_transfer_check import agreement

TERMS = ('net', 'circulation')
MID = {k: v[1] for k, v in AXES.items()} | {'order': 28, 'angles': ANGLES//2}
PROBES = 12
LARGEST = max(WINDOWS)


def inputs():
    study.verify_manifest('r360', 30)
    refs = references()
    previous = {row['release']: row for row in read('r359/comparison.csv')}
    require(previous.keys() == refs.cases.keys(), 'prior controls')
    for k, row in previous.items():
        require(row['decision'] == 'sufficient' and saved_interval(row, 'factor') == refs.factor
                and saved_interval(row, 'effect') == saved_interval(refs.exact[k], 'effect')
                and saved_interval(row, 'base') == saved_interval(refs.exact[k], 'pct'),
                'prior estimate')
    return refs


def manufactured():
    center, radius = np.array([4.1705, -.403]), 1.26

    def field(xz, width=0.):
        x, z = (xz-center).T
        a, b = x**3+x*width**2/4, z**3+z*width**2/4
        return SHIFT+np.column_stack((a-2*b+3*x, .5*b+3*a-2*z))

    source = SquareSource.sample(center, 10, field)
    xy = center+np.array([[1., .71], [-3., 3.], [2., -1.5], [0., 0.], [-1., 1.]])
    result = []
    for width in WINDOWS:
        ref = field(xy, width)
        patch = source.average(width)
        err = within([patch.evaluate(xy)-ref, source.average(width, True).evaluate(xy)-ref,
                      square_rule(xy, width, 4, field)-ref], 1e-9, 'polynomial averages')
        second = leading(source.average(0.), width).evaluate(xy)
        within(ref-field(xy)-second, 1e-9, 'cubic leading moment')
        for sign in (1, -1):
            c = TrigRim(center, sign, np.full(64, radius))
            exact = np.pi*radius**2*np.array([1.+1.5*(3*radius**2+width**2)/4,
                                              -5*sign*(3*radius**2+width**2)/4])
            row = line(c, patch, 2048)
            discrepancy = within([np.array([row[k] for k in TERMS])-exact,
                                  area(c, patch, 1024)-exact], 1e-8, 'disk control')
            result.append(dict(width_mm=width, normal_y=sign, velocity=err, discrepancy=discrepancy,
                               expected_net=exact[0], expected_circulation=exact[1], **row))
    return result


def probes(o, origin, source, width, rows):
    curve = o.curves[origin, 'fine']
    points = curve.path((np.arange(PROBES)+.43)*TAU/PROBES)[0]
    lab = o.labs[FINE.source]
    ref = source.average(width).evaluate(points)
    alt = source.average(width, True).evaluate(points)
    def direct(order):
        return square_rule(points, width, order, lambda x: planar_velocity(lab, x))
    coarse, middle, fine = (direct(order) for order in (4, 6, 8))
    changes = dict(primitive=within(ref-alt, 1e-8, 'primitive'),
                   quadrature=within(middle-fine, 1e-8, 'Gaussian refinement'),
                   velocity=within(ref-fine, 1e-8, 'Gaussian nodes'))
    rows.append(dict(**o.meta(), origin=origin, width_mm=width, count=PROBES,
                     first_change=abs(coarse-middle).max(), **changes))
    return TAU*curve.speed_bounds()[0]*sum(changes.values())


def measurement(o, sources, width, model, tables):
    require(model == 'mean' or (model == 'leading' and width == LARGEST), 'model')
    meta = dict(**o.meta(), width_mm=width, model=model)
    by_origin = {}
    parts = {term: [] for term in TERMS}
    fields = {}
    for key, source in sources.items():
        for primitive in (False, True):
            if model == 'mean':
                patch = source.average(width, primitive)
            else:
                patch = leading(source.average(0., primitive), width)
            fields[*key, primitive] = patch
    fine_patch = fields[FINE.source, ORDER, False]
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        rows = {}
        detail = dict(**meta, origin=origin)

        def evaluate(name, patch, rim, count=ANGLES, shifted=False):
            row = rows[name] = line(rim, patch, count, shifted)
            tables['budgets'].append(dict(**detail, setting=name, **row))

        for name, orders in SETTINGS.items():
            evaluate(name, fields[orders.source, ORDER, False], o.curves[origin, name])
        for n in (24, 28):
            evaluate(f'order_{n}', fields[FINE.source, n, False], curve)
        evaluate(f'angles_{ANGLES//2}', fine_patch, curve, ANGLES//2)
        evaluate('primitive', fields[FINE.source, ORDER, True], curve, ANGLES//2, True)
        integral = area(curve, fine_patch)
        direct = 0.
        if model == 'mean':
            direct = probes(o, origin, sources[FINE.source, ORDER], width, tables['probes'])
            within(direct, FLOOR, 'release probe flux')
        fine = by_origin[origin] = rows['fine']
        for i, k in enumerate(TERMS):
            def diff(x):
                return within(x-fine[k], FLOOR, 'agreement '+k)
            last = {a: diff(rows[f'{a}_{v}'][k]) for a, v in MID.items()}
            terms = dict(floor=FLOOR, drift=within(fine['drift_'+k], FLOOR, 'drift'),
                         primitive=diff(rows['primitive'][k]), area=diff(integral[i]),
                         probe=direct, **last)
            parts[k].append(dict(**detail, term=k, surface=integral[i],
                                 **terms, subtotal=sum(terms.values())))
    out = {}
    peak, other = (by_origin[k] for k in ORIGINS)
    for k in TERMS:
        shift = within(peak[k]-other[k], FLOOR, 'origin '+k)
        numerical = max(r['subtotal'] for r in parts[k])+shift
        remainder = max(v['integral_remainder'] for v in by_origin.values())
        error = numerical+remainder
        out[k] = Interval.around(peak[k], error)
        for r in parts[k]:
            tables['uncertainty'].append(dict(**r, shift=shift, numerical=numerical,
                                              remainder=remainder, total=error))
    tables['rims'].append(dict(**meta, **study.columns(**out)))
    return out


def changes(o, sources, tables):
    means = {w: measurement(o, sources, w, 'mean', tables) for w in WINDOWS}
    first = measurement(o, sources, LARGEST, 'leading', tables)
    point = means[0.]
    loop = fixed(o.labs[FINE.source].release.gamma*5e5)
    agreement(point['net'], o.net, 2*FLOOR, 'point control')
    agreement(point['circulation'], loop, 2*FLOOR, 'signed circulation')
    predicted = {}
    for w, result in means.items():
        for k, value in result.items():
            q = fixed((w/LARGEST)**2)*first[k]
            if k == 'net':
                predicted[w] = q
            delta = value-point[k]
            terms = dict(mean=value, point=point[k], change=delta, quadratic=q, higher=delta-q)
            tables['changes'].append(dict(**o.meta(), width_mm=w, term=k, **study.columns(**terms)))
    return {w: result['net'] for w, result in means.items()}, predicted


def compare(exact, factor, front, back, predictions, zero):
    row = study.compare(front, back, factor, exact)
    effect = saved_interval(exact, 'effect')
    base = saved_interval(zero, 'estimate')
    delta = saved_interval(row, 'estimate')-base
    changes = [r-saved_interval(zero, k) for r, k in zip((front, back), SIDES, strict=True)]
    full = factor*(changes[0]-changes[1])
    agreement(delta, full, 1e-9, 'width decomposition')
    quadratic = factor*(predictions[0]-predictions[1])
    higher = delta-quadratic
    def percent(v):
        return study.PERCENT*v/effect
    prediction = add(base, quadratic)
    prediction_pct = percent(prediction-effect)
    return dict(**row, **study.columns(zero=base, front_mean=changes[0], back_mean=changes[1],
                averaging=delta, averaging_pct=percent(delta), quadratic=quadratic,
                quadratic_pct=percent(quadratic), higher=higher, higher_pct=percent(higher),
                prediction=prediction, prediction_pct=prediction_pct))


def run(folder):
    refs = inputs()
    folder.mkdir()
    checks = dict(polynomial=manufactured(), linear=ring_map.controls(), geometry=[], direct=[],
                  source_half_width=HALF, output_half_width=WIDTH)
    save_json(folder/'controls.json', checks)
    tables = {k: [] for k in ('budgets', 'uncertainty', 'probes', 'rims', 'changes', 'comparison')}
    for label in GAPS:
        sides = {}
        for o in outlines(refs, label, checks):
            sides[o.side] = changes(o, release_patches(o, FINE.source), tables)
            print(label, o.side, 'verified', flush=True)
            save_json(folder/'controls.json', checks)
        row = refs.exact[label]
        nets = [sides[k][0] for k in SIDES]
        zero = study.compare(nets[0][0.], nets[1][0.], refs.factor, row)
        for w in WINDOWS:
            predictions = [sides[k][1][w] for k in SIDES]
            result = compare(row, refs.factor, nets[0][w], nets[1][w], predictions, zero)
            tables['comparison'].append(dict(release=label, width_mm=w, **result))
            print(label, w, result['decision'], result['pct'], result['error_pct'],
                  result['averaging_pct'], result['quadratic_pct'], flush=True)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
    require(tuple(map(len, tables.values())) == (780, 120, 48, 30, 48, 12), 'window inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
