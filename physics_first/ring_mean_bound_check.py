"""Enclose the centered mixed contribution, then reconstruct all R362 placements."""
import argparse
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_reconstruct_check as survey
from .ring_average import HALF, WINDOWS, SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import GAPS, PLACEMENTS, TAU, TrigRim, planar_velocity, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound import COUNT, PARTS, coefficients, densities, enclosure, expand, split, terms
from .ring_mean_modes import LOCAL, REACH, catalogue, gauss_modes, mode_data, mode_values
from .ring_mixed import FLOOR, H, ORDER, rim_data
from .ring_mixed_check import MID, cuts
from .ring_offsets_check import add
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_transfer_check import agreement

LIMITS = ('constant', 'zero', 'mixed')


def inputs():
    study.verify_manifest('r363', 43)
    refs = survey.inputs()[0]
    previous = {survey.index(r): r for r in read('r362/comparison.csv')}
    rims = {(*survey.index(r), r['side']): r for r in read('r362/charged.csv')}
    require(len(previous) == 48 and len(rims) == 96, 'R362 grid')
    for k, row in previous.items():
        require(row['decision'] == 'pass', 'prior result')
        for name in ('factor', 'effect'):
            require(saved_interval(row, name) == saved_interval(refs.exact[k[0]], name),
                    'changed '+name)
    return refs, previous, rims


def quartic(t, rho):
    lam = rho**2
    return (-(1+t)*t*(1-t)*(2-t) + (lam/24)*(12*t*t-12*t-2)
            + lam**2*(1/80-1/24))


def manufactured():
    bounds = mode_data()
    t = np.linspace(0., 1., 513)
    modes = []
    for ratio in (0., .25, .5, .75, 1.):
        values = mode_values(t, ratio)
        other = gauss_modes(t, ratio)
        require(np.all(values >= bounds['low']-1e-12) and np.all(values <= bounds['high']+1e-12),
                'mode range')
        difference = within(values-other, 1e-12, 'direct averages')
        fourth = within(values[:, 4]-8*quartic(t, ratio)/float(REACH)**4, 1e-13, 'fourth mode')
        modes.append(dict(ratio=ratio, discrepancy=difference, quartic=fourth))
    center = np.array([.061, -.017])
    phase = (.125, .625)

    def velocity(p):
        x, z = p.T
        v = (x*z)**4
        return np.column_stack((v+3*x, -.4*v-2*z))

    source = SquareSource.sample(center, 10, velocity)
    records = []
    for sign in (1, -1):
        c = TrigRim(center, sign, np.full(64, 1.1))
        theta, w = quadrature(cuts(c, phase, AxisCuts()), 12)
        xz, normal = rim_data(c, theta)
        control = enclosure(source, c, expand(source, c, 2048))
        for ratio in (0., .625, 1.):
            ex, ez = H**4*quartic((xz/H-phase).T % 1, ratio)
            x, z = xz.T
            expected = (ex*z**4+ez*x**4+ex*ez)*(normal @ [1., -.4])
            first = densities(source, c, theta, phase, ratio)
            second = densities(source, c, theta, phase, ratio, True)
            mismatch = within([first.sum(axis=1)-expected, second.sum(axis=1)-expected,
                               *(first-second).T], 1e-9, 'polynomial split')
            mixed = w @ first[:, -1]
            require(abs(mixed) < control['mixed'] and abs(w @ expected) > 1e-6, 'disk bound')
            records.append(dict(normal_y=sign, ratio=ratio, expected=w @ expected, mixed=mixed,
                                limit=control['mixed'], discrepancy=mismatch))
    return dict(modes=modes, disk=records)


def probes(o, sources):
    source = sources[FINE.source, ORDER]
    curve = o.curves['peak', 'fine']
    theta = (np.arange(128)+.37)*TAU/128
    xz, main = coefficients(source, curve, theta)
    _, other = coefficients(source, curve, theta, True)
    coeff = within(main-other, 1e-9, 'local expansion')
    square = np.linspace(-HALF, HALF, 17)
    mesh = o.center+np.stack(np.meshgrid(square, square, indexing='ij'), axis=-1).reshape(-1, 2)
    mesh = np.where(abs(mesh-o.center) > HALF, np.nextafter(mesh, o.center), mesh)
    points = np.vstack((mesh, xz, xz+[LOCAL, -LOCAL], xz+[-LOCAL, LOCAL]))
    v = (points-o.center)/HALF
    require(abs(v).max() <= 1., 'probe coverage')
    basis = np.polynomial.chebyshev.chebvander
    x, z = (basis(a, ORDER-1) for a in v.T)
    values = np.column_stack([np.sum((x @ coeff0)*z, axis=1) for coeff0 in source.coefficients])
    vel = within(values-planar_velocity(o.labs[FINE.source], points), 1e-8, 'off-node velocity')
    return dict(**o.meta(), count=len(points), local=coeff, velocity=vel,
                clearance=HALF-o.extent-LOCAL)


def bound(o, sources, tables):
    groups = {}
    for origin in ORIGINS:
        rows = groups[origin] = {}
        curve = o.curves[origin, 'fine']
        source = sources[FINE.source, ORDER]

        def setting(name, patch, rim, angles=COUNT, independent=False):
            expansion = expand(patch, rim, angles, independent)
            values = rows[name] = enclosure(patch, rim, expansion)
            tables['budgets'].append(dict(**o.meta(), origin=origin, setting=name, angles=angles,
                                          order=patch.coefficients.shape[1], degree=expansion.degree,
                                          **values))
            return expansion

        fine = setting('fine', source, curve)
        for name, orders in SETTINGS.items():
            if name != 'fine':
                setting(name, sources[orders.source, ORDER], o.curves[origin, name])
        for n in (24, 28):
            setting(f'order_{n}', sources[FINE.source, n], curve)
        setting(f'samples_{COUNT//2}', source, curve, COUNT//2)
        alt = setting('independent', source, curve, COUNT//2, True)
        within([fine.rms-alt.rms, fine.means-alt.means], 1e-9, 'independent coefficients')
        if origin == 'peak':
            pieces = terms(fine)
            for i, j in product(range(ORDER-4), repeat=2):
                tables['terms'].append(dict(**o.meta(), x_mode=i+4, z_mode=j+4,
                                             rms=fine.rms[i, j], mean=fine.means[i, j],
                                             **{k: v[i, j] for k, v in pieces.items()}))
    out = {}
    for term in LIMITS:
        details = []
        first, other = (groups[o0]['fine'][term] for o0 in ORIGINS)
        shift = within(first-other, FLOOR, 'origin')
        for origin, settings in groups.items():
            value = settings['fine'][term]
            def change(name):
                return within(value-settings[name][term], FLOOR, term+' '+name)
            changes = {k: change(f'{k}_{n}') for k, n in MID.items()}
            parts = dict(floor=FLOOR, independent=change('independent'), **changes)
            details.append(dict(**o.meta(), term=term, origin=origin, **parts,
                                subtotal=sum(parts.values())))
        total = max(d['subtotal'] for d in details)+shift
        tables['uncertainty'].extend(dict(**d, shift=shift, total=total) for d in details)
        out[term] = Interval.around(first, total)
    tables['rims'].append(dict(**o.meta(), **study.columns(**out)))
    return out


def observed(o, source, limits, archived, tables):
    cache = AxisCuts()
    result = {}
    for width, phase in product(WINDOWS, PLACEMENTS):
        meta = dict(**o.meta(), width_mm=width, **study.properties((H, *phase)))
        by_origin, errors = [], []
        for origin in ORIGINS:
            curve = o.curves[origin, 'fine']
            points = cuts(curve, phase, cache)
            def integrate(order, other=False):
                return split(source, curve, points, phase, width/H, order, other)
            values = integrate(12)
            last = abs(values-integrate(8))
            alt = abs(values-integrate(12, True))
            within([last, alt], FLOOR, 'observed refinement')
            by_origin.append(values)
            errors.append(last+alt)
            for i, part in enumerate(PARTS):
                tables['probes'].append(dict(**meta, origin=origin, term=part, value=values[i],
                                              last=last[i], independent=alt[i]))
        shift = abs(by_origin[0]-by_origin[1])
        within(shift, FLOOR, 'observed origin')
        errors = np.maximum(*errors)+shift+FLOOR
        pieces = {k: Interval.around(by_origin[0][i], errors[i]) for i, k in enumerate(PARTS)}
        agreement(pieces['constant'], limits['constant'], FLOOR, 'constant integral')
        require(abs(pieces['mixed'].value) < limits['mixed'].value, 'residual enclosure')
        rebuilt = result[width, *phase] = add(o.net, *pieces.values())
        previous = saved_interval(archived[o.label, width, *phase, o.side], 'net')
        diff = agreement(rebuilt, previous, 6*FLOOR, 'side reconstruction')
        tables['observations'].append(dict(**meta, **study.columns(base=o.net, **pieces,
            rebuilt=rebuilt, direct=previous, discrepancy=diff)))
    return result


def combine(label, factor, previous, limits, observed_nets, tables):
    effect = saved_interval(previous[label, 0., 0., 0.], 'effect')
    margins = []
    for w, phase in product(WINDOWS, PLACEMENTS):
        old = previous[label, w, *phase]
        margins.append(saved_interval(old, 'margin'))
        a, b = (observed_nets[side][w, *phase] for side in SIDES)
        rebuilt = factor*(a-b)
        target = saved_interval(old, 'estimate')
        diff = agreement(rebuilt, target, 12*FLOOR*factor.high, 'estimate reconstruction')
        tables['checks'].append(dict(release=label, width_mm=w, **study.properties((H, *phase)),
            **study.columns(rebuilt=rebuilt, direct=target, discrepancy=diff)))
    margin = Interval(*(min(getattr(m, k) for m in margins) for k in ('value', 'low', 'high')))
    parts = dict(factor=factor, effect=effect, observed=margin)
    for name in LIMITS:
        a, b = (limits[s][name] for s in SIDES)
        value = (a-b) if name == 'constant' else add(a, b)
        denom = effect if name == 'constant' else abs(effect)
        parts[name] = study.PERCENT*(factor*value)/denom
    left = margin-parts['mixed']
    gain = parts['zero']-parts['mixed']
    result = dict(release=label, decision='room' if left.sign == 'positive' else 'inconclusive',
                  **study.columns(**parts, gain=gain, left=left))
    tables['comparison'].append(result)
    return result


def run(folder):
    refs, previous, rims = inputs()
    folder.mkdir()
    modes, exact, _ = catalogue()
    write_csv(folder/'modes.csv', modes)
    write_csv(folder/'coefficients.csv', exact)
    tests = dict(**manufactured(), geometry=[], direct=[], patches=[])
    save_json(folder/'controls.json', tests)
    tables = {k: [] for k in ('budgets', 'terms', 'uncertainty', 'rims', 'probes', 'observations',
                              'checks', 'comparison')}
    for label in GAPS:
        bounds, nets = {}, {}
        for o in outlines(refs, label, tests):
            fields = release_patches(o, FINE.source)
            tests['patches'].append(probes(o, fields))
            save_json(folder/'controls.json', tests)
            limits = bounds[o.side] = bound(o, fields, tables)
            nets[o.side] = observed(o, fields[FINE.source, ORDER], limits, rims, tables)
            print(label, o.side, limits['mixed'], flush=True)
        summary = combine(label, refs.factor, previous, bounds, nets, tables)
        print(label, summary['decision'], summary['high_mixed'], summary['low_left'], flush=True)
        for name, values in tables.items():
            write_csv(folder/(name+'.csv'), values)
    require(tuple(map(len, tables.values())) == (156, 4704, 36, 6, 768, 96, 48, 3),
            'centered bound inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
