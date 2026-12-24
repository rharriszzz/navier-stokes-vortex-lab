"""Check centered and uncentered interaction bounds for mismatched square widths."""
import argparse
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from math import fsum
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_width_sites_check as prior
from .ring_assumed_width import evaluate
from .ring_average import SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import SHIFT, TrigRim, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound import COUNT
from .ring_mean_bound_check import probes
from .ring_mean_modes import REACH
from .ring_mixed import FLOOR, H, ORDER, rim_data, upper
from .ring_mixed_check import MID, cuts
from .ring_offsets import PHASES
from .ring_offsets_check import add, maximum
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_transfer_check import agreement
from .ring_width_bound import PARTS, densities, enclosure, moments, split, terms
from .ring_width_modes import catalogue, combine, direct, mode_data, values

LABEL = prior.LABEL
SITES = dict(original=(0, 16384), **prior.SITES)
LIMITS = ('constant', 'uncentered', 'mixed')


def inputs():
    study.verify_manifest('r369', 102)
    refs, cases = prior.inputs()
    require({c.name: c.knots for c in cases} == prior.SITES and PHASES == 32768, 'R368 sites')
    integrals, compared = {}, {}
    for folder in ('r367', 'r368'):
        for r in read(folder+'/integrals.csv'):
            if r['basis'] == 'bernstein' and r['term'] == 'net':
                key = r.get('site', 'original'), r['side'], int(r['index'])
                require(key not in integrals, 'duplicate signed measurement')
                integrals[key] = saved_interval(r, 'integral')
        for r in read(folder+'/bernstein.csv'):
            key = r.get('site', 'original'), int(r['index'])
            require(key not in compared, 'duplicate contrast')
            compared[key] = saved_interval(r, 'estimate')
            for k in ('effect', 'factor'):
                require(saved_interval(r, k) == saved_interval(refs.exact[LABEL], k),
                        'changed physical quantity')
    require(set(compared) == set(product(SITES, range(3))) and
            set(integrals) == set(product(SITES, SIDES, range(3))), 'signed control inventory')
    for key, estimate in compared.items():
        name, i = key
        f, b = [integrals[name, s, i] for s in SIDES]
        require(refs.factor*(f-b) == estimate, 'archived estimate')
    return refs, integrals, compared


def quartic(t, b):
    """Error on a fourth power in local cell units with full-width input means."""
    p = (1+t)*t*(1-t)*(2-t)
    return -p + b*(12*t*t-12*t-2)/24 + 1/80-b/24


def manufactured():
    old = [r for r in read('r363/coefficients.csv') if int(r['width_index']) == 16]
    new = [r for r in catalogue()[1] if r['endpoint'] == 1]
    require(len(old) == len(new) == ORDER, 'endpoint inventory')
    for r, s in zip(old, new, strict=True):
        def exact(row):
            return [F(int(a), int(row['denominator'])) for a in row['numerators'].split()]
        require(int(r['mode']) == s['mode'] and exact(r) == exact(s), 'R363 endpoint')
    t = np.linspace(0., 1., 513)
    test, alt = values(t), direct(t)
    bounds = mode_data()
    require(np.all(test >= bounds['low'][:, None, :]-1e-12) and
            np.all(test <= bounds['high'][:, None, :]+1e-12), 'mode range')
    errors = within(test-alt, 1e-12, 'direct mode averages')
    for b in (0, 1):
        fourth = 8*quartic(t, b)/float(REACH)**4-8*(1-b)/(12*float(REACH)**2)
        within(test[b, :, 4]-fourth, 1e-13, 'fourth mode')
        within(test[b, :, 2]-2*(1-b)/75, 1e-13, 'second mode')
    center = np.array([.061, -.017])
    phase = (.125, .625)

    def velocity(p):
        x, z = p.T
        return SHIFT+(x**4*z**4)[:, None]*[1., -.4]

    source = SquareSource.sample(center, 10, velocity)
    records = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        theta, w = quadrature(cuts(curve, phase, AxisCuts()), 12)
        xz, normal = rim_data(curve, theta)
        actual = densities(source, curve, theta, phase)
        other = densities(source, curve, theta, phase, True)
        p = ((xz/H-phase) % 1.).T
        def corrected(axis):
            x = xz[:, axis]
            return np.stack([x**4+(1-b)*.5*x*x*H**2+H**4*quartic(p[axis], b)
                             for b in (0, 1)])
        products = corrected(0)[:, None, :]*corrected(1)[None, :, :]
        expected = (combine(products)-xz[:, 0]**4*xz[:, 1]**4)*(normal @ [1., -.4])
        drift = within(actual-other, 1e-9, 'independent disk terms')
        limits = enclosure(source, curve, moments(source, curve, 2048))
        for q in range(3):
            mismatch = within([x[q].sum(axis=1)-expected[q] for x in (actual, other)], 1e-9,
                              'mismatched fourth powers')
            mixed = w @ actual[q, :, -1]
            require(abs(mixed) < limits[q]['mixed'] and abs(w @ expected[q]) > 1e-6,
                    'displaced disk interaction')
            records.append(dict(normal_y=sign, index=q, expected=w @ expected[q], mixed=mixed,
                                limit=limits[q]['mixed'], discrepancy=mismatch, alternate=drift))
    return dict(direct_modes=errors, matched_rows=len(new), disk=records)


def bound(o, sources, tables):
    groups = {}
    for origin in ORIGINS:
        settings = groups[origin] = {}
        source, curve = sources[FINE.source, ORDER], o.curves[origin, 'fine']

        def setting(name, patch, rim, angles=COUNT, independent=False):
            data = moments(patch, rim, angles, independent)
            settings[name] = enclosure(patch, rim, data)
            for q, row in enumerate(settings[name]):
                tables['budgets'].append(dict(**o.meta(), origin=origin, setting=name, index=q,
                    angles=angles, order=patch.coefficients.shape[1], degree=data.degree, **row))
            return data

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
            for i, j in product(range(ORDER), repeat=2):
                tables['moments'].append(dict(**o.meta(), x_mode=i, z_mode=j,
                    mean=fine.means[i, j], rms=fine.rms[i, j]))
    result = {}
    for q, term in product(range(3), LIMITS):
        first, other = (groups[r]['fine'][q][term] for r in ORIGINS)
        shift = within(first-other, FLOOR, 'origin')
        details = []
        for origin, settings in groups.items():
            value = settings['fine'][q][term]
            def change(name):
                return within(value-settings[name][q][term], FLOOR, term+' '+name)
            changes = {k: change(f'{k}_{n}') for k, n in MID.items()}
            parts = dict(floor=FLOOR, independent=change('independent'), **changes)
            details.append(dict(**o.meta(), index=q, term=term, origin=origin, **parts,
                                subtotal=upper(fsum(parts.values()))))
        total = upper(max(d['subtotal'] for d in details)+shift)
        tables['uncertainty'].extend(dict(**d, shift=shift, total=total) for d in details)
        result[q, term] = Interval.around(first, total)
    for q in range(3):
        tables['rims'].append(dict(**o.meta(), index=q, **study.columns(
            **{k: result[q, k] for k in LIMITS})))
    return result


def observed(o, source, limits, archive, tables):
    cache, nets = AxisCuts(), {}
    shift = source.coefficients.copy()
    shift[:, 0, 0] += SHIFT
    moved = replace(source, coefficients=shift)
    for site, knots in SITES.items():
        phase = tuple(i/PHASES for i in knots)
        results, changes = [], []
        meta = dict(**o.meta(), site=site, **study.properties((H, *phase)))
        for origin in ORIGINS:
            curve = o.curves[origin, 'fine']
            points = cuts(curve, phase, cache)
            fine = split(source, curve, points, phase)
            last = abs(fine-split(source, curve, points, phase, 8))
            alt = abs(fine-split(source, curve, points, phase, 12, True))
            drift = abs(fine-split(moved, curve, points, np.array(phase)+[3., -2.]))
            within([last, alt], FLOOR, 'independent measurements')
            within(drift, 1e-8, 'periodic translation with drift')
            results.append(fine)
            changes.append(FLOOR+last+alt+drift)
            for q, i in product(range(3), range(4)):
                tables['probes'].append(dict(**meta, origin=origin, index=q, part=PARTS[i],
                    value=fine[q, i], gauss=last[q, i], independent=alt[q, i], drift=drift[q, i]))
        shift = abs(results[0]-results[1])
        within(shift, FLOOR, 'origin change')
        errors = np.maximum(*changes)+shift
        for q in range(3):
            components = {k: Interval.around(results[0][q, i], upper(errors[q, i]))
                          for i, k in enumerate(PARTS)}
            agreement(components['constant'], limits[q, 'constant'], FLOOR, 'constant')
            require(abs(components['mixed'].value) < limits[q, 'mixed'].value,
                    'mixed term outside bound')
            rebuilt = nets[site, q] = add(o.net, *components.values())
            measured = archive[site, o.side, q]
            delta = agreement(rebuilt, measured, 6*FLOOR, 'side reconstruction')
            tables['observations'].append(dict(**meta, index=q, **study.columns(base=o.net,
                **components, rebuilt=rebuilt, direct=measured, discrepancy=delta)))
    return nets


def combine_limits(refs, limits, nets, compared, tables):
    factor = refs.factor
    effect = saved_interval(refs.exact[LABEL], 'effect')
    for key, interval in compared.items():
        site, q = key
        f, b = (nets[s][key] for s in SIDES)
        estimate = factor*(f-b)
        diff = agreement(estimate, interval, 12*FLOOR*factor.high, 'estimate')
        tables['checks'].append(dict(site=site, index=q, **study.columns(
            rebuilt=estimate, direct=interval, discrepancy=diff)))
    result = []
    for q in range(3):
        parts = {}
        for k in LIMITS:
            a, b = (limits[s][q, k] for s in SIDES)
            term = a-b if k == 'constant' else add(a, b)
            denom = effect if k == 'constant' else abs(effect)
            parts[k] = study.PERCENT*(factor*term)/denom
        result.append(parts)
        tables['comparison'].append(dict(release=LABEL, index=q, **study.columns(
            factor=factor, effect=effect, **parts, gain=parts['uncentered']-parts['mixed'])))
    combined = maximum(*(r['mixed'] for r in result))
    tables['overall'].append(dict(release=LABEL, **study.columns(mixed=combined)))
    controls = read('r368/bernstein.csv')
    for a in (F(38, 100), F(4, 10), F(1, 2)):
        mixed = evaluate([r['mixed'] for r in result], a)
        for site in SITES:
            group = (read('r367/bernstein.csv') if site == 'original'
                     else [r for r in controls if r['site'] == site])
            margin = evaluate(prior.columns_for(group, 'margin'), a)
            left = margin-mixed
            tables['room'].append(dict(site=site, assumed_mm=float(a),
                **study.columns(observed=margin, mixed=mixed, left=left)))


def run(folder: Path):
    refs, integrals, compared = inputs()
    folder.mkdir()
    modes, exact, _ = catalogue()
    write_csv(folder/'modes.csv', modes)
    write_csv(folder/'coefficients.csv', exact)
    tests = dict(**manufactured(), geometry=[], direct=[], patches=[])
    tables = {k: [] for k in ('budgets', 'moments', 'uncertainty', 'rims', 'probes',
                              'observations', 'checks', 'comparison', 'overall', 'room')}
    limits, nets = {}, {}
    for o in outlines(refs, LABEL, tests):
        sources = release_patches(o, FINE.source)
        tests['patches'].append(probes(o, sources))
        save_json(folder/'controls.json', tests)
        limits[o.side] = bound(o, sources, tables)
        nets[o.side] = observed(o, sources[FINE.source, ORDER], limits[o.side], integrals, tables)
        print(o.side, 'verified', flush=True)
    combine_limits(refs, limits, nets, compared, tables)
    require(tuple(map(len, tables.values())) == (156, 2048, 36, 6, 144, 18, 9, 3, 1, 9),
            'interaction inventory')
    for name, rows in tables.items():
        write_csv(folder/(name+'.csv'), rows)
    for r in tables['comparison']:
        print(r['index'], r['constant'], r['high_uncentered'], r['high_mixed'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
