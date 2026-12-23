"""Check R346 sign geometry, numerical sensitivities and matched comparisons."""
import argparse
import json
from hashlib import sha256
from math import erf, fsum
from pathlib import Path

import numpy as np

from .ring_contour_check import FINE, VARIATIONS
from .ring_exchange_check import SETTINGS
from .ring_partition import (FLOORS, L, SCALE, T_ERR, W_ERR, Partition, certify,
                             coefficients, difference, evaluate, interpolate, local, physical)
from .ring_radius import A, FRACTIONS, GAMMA, GAPS, NU, Section, require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_spin import Reading
from .ring_spin_check import StretchColumn, decisions
from .ring_thresholds import write_csv

DEGREE = 32
AXES = dict(**VARIATIONS, degree=(16, 24))
RESOLUTIONS = dict(SETTINGS, degree_16=FINE, degree_24=FINE)
FRACTIONAL = 5e-5


def inputs():
    for entry in (EVIDENCE/'r346/inputs.sha256').read_text().splitlines():
        digest, name = entry.split()
        require(sha256(Path(name).read_bytes()).hexdigest() == digest, name)
    saved = {}
    for row in read('r345/budgets.csv'):
        key = (float(row.pop('gap_mm')), row.pop('case'), float(row.pop('fraction')),
               row.pop('origin'), row.pop('resolution'))
        saved[key] = {k: float(v) for k, v in row.items()}
    rates = {(float(r['gap_mm']), r['case'], float(r['fraction'])): r
             for r in read('r345/rates.csv') if r['case'] != 'difference'}
    require(len(saved) == 264 and len(rates) == 12, 'R345 inputs')
    return saved, rates


def example(bias=0.):
    """Gaussian with linear net fractional tendency, or an offset linear cut."""
    axis = L*np.cos(np.arange(DEGREE+1)*np.pi/DEGREE)
    x, y = np.meshgrid(axis, axis, indexing='ij')
    r2 = x*x+y*y
    w = GAMMA/(np.pi*A*A)*np.exp(-r2)
    diffusion = 4*NU/A**2*(r2-1)*w
    t = (y-bias)*100 if bias else 2*w*y
    strain = (t-diffusion)/w
    return coefficients(np.stack((w, t, -strain, -w*strain, diffusion)))


def controls():
    scale = GAMMA/(np.pi*A**2)
    tests = []
    for bias in (0., 1e-7):
        c = example(bias)
        certify(c, scale*.25, scale*.75, T_ERR, W_ERR)
        for f in FRACTIONS:
            cut = Partition(c, [.02, -.01], scale*(1-f), scale)
            radius = np.sqrt(-np.log1p(-f))
            area = SCALE*np.pi*radius**2
            flux = 1e6*f*GAMMA
            viscous = -4*NU/A**2*1e6*GAMMA*radius**2*(1-f)
            a = np.sqrt(radius**2-bias**2)
            cap = SCALE*(radius**2*np.arccos(bias/radius)-bias*a)
            if bias:
                gain = 100*(2*SCALE*a**3/3-bias*cap)
                net = -100*bias*area
            else:
                gain = SCALE*scale*(np.sqrt(np.pi)*erf(radius)-2*radius*(1-f))
                net = 0.
            exact = dict(area=area, flux=flux, tendency=net, gain_area=cap,
                         gain=gain, loss=net-gain)
            main = cut.integrate(128, 16)
            other = cut.integrate(96, 0, green=True)
            for key, value in exact.items():
                for row in (main, other):
                    within(row[key]-value, FLOORS[key], 'known '+key)
            if not bias:
                for row in (main, other):
                    within(row['gain_flux']-flux/2, FLOORS['flux'], 'half flux')
            within(main['diffusion']-viscous, FLOORS['diffusion'], 'Gaussian diffusion')
            within(main['weight']+net-viscous, FLOORS['weight'], 'Gaussian weights')
            tests.append(dict(bias=bias, fraction=f, exact=exact, main=main, green=other))

    # Exercise the actual derivative code with uniform axial strain.
    column = StretchColumn(2.)
    r = np.linspace(.01, 1.2, 47)
    p = A*r[:, None]*column.basis[0]
    source, drift = local(column, p)
    fd, _ = local(column, p, 128)
    exact = scale*np.exp(-r*r)*(2+4*NU/A**2*(r*r-1))
    errors = [within(data[1]-exact, T_ERR, 'column tendency') for data in (source, fd)]
    return dict(analytic=tests, column_errors=errors, column_drift=drift, fields=[], isolated=[])


def fields(section, scale, level_error):
    """Build the two independent determinations on different Cartesian nodes."""
    primary, drift = interpolate(section, DEGREE)
    models = {'fine': primary}
    for n in AXES['degree']:
        models[f'degree_{n}'] = interpolate(section, n)[0]
    for n in AXES['source']:
        models[f'source_{n}'] = interpolate(Section(section.gap, section.paired, n), DEGREE)[0]
    fd = {n: interpolate(section, 28, divisor=n)[0] for n in (32, 64, 128)}
    estimates = dict(degree=difference(primary, models['degree_24']),
                     source=difference(primary, models['source_256']),
                     independent=difference(primary[:2], fd[128]),
                     divisor=difference(fd[128], fd[64]))
    sensitivity = np.array([W_ERR, T_ERR+drift, 0., 0., 0.])
    for axis, change in estimates.items():
        within(change[0], W_ERR, axis+' w')
        within(change[1], T_ERR, axis+' T')
        sensitivity[:len(change)] += change
    dw, dt = sensitivity[:2]
    dw += level_error
    bounds = certify(primary, scale*.24, scale*.76, dt, dw)
    alt = certify(fd[128], scale*.24, scale*.76, dt, dw)
    # Charge the entire ambiguous strip. R339 gives -dw/dr > .02*scale
    # on every relevant ray in core coordinates.
    boundary = SCALE*2*np.pi*1.4*2*dw/(.02*scale)
    sign = SCALE*(2*L)*2*dt/bounds['slope']
    report = dict(bounds=bounds, independent_bounds=alt, drift=drift, level_error=level_error,
                  changes={k: v.tolist() for k, v in estimates.items()},
                  sensitivity=sensitivity.tolist(), boundary=boundary, sign=sign,
                  maxima=abs(primary).sum(axis=(1, 2)).tolist())
    return models, fd, report


def trace(section, cut, independent, tag, curves):
    """Check direct rates on the graph, contacts and rim and save both curves."""
    line = cut.graph(np.linspace(*cut.contacts[:, 0], 129))
    rim = cut.rim(np.linspace(0, 2*np.pi, 256, endpoint=False))
    x, y = np.r_[line.x, rim.x], np.r_[line.y, rim.y]
    points = physical(section, x, y)
    exact, drift = local(section, points)
    fd, _ = local(section, points, 128)
    fit = evaluate(cut.c[:2], x, y)
    n = len(line.x)
    result = dict(contact=within(np.linalg.norm(independent.contacts-cut.contacts, axis=1),
                                 1e-5, 'contact displacement'), drift=drift,
                  level=within((exact[0, n:]-cut.level)/cut.scale, 1e-10, 'direct rim'),
                  zero=within(exact[1, :n], T_ERR, 'direct zero'),
                  w=within(fit[0]-exact[0], W_ERR, 'fit w'),
                  t=within(fit[1]-exact[1], T_ERR, 'fit T'),
                  fd_w=within(fd[0]-exact[0], W_ERR, 'direct FD w'),
                  fd_t=within(fd[1]-exact[1], T_ERR, 'direct FD T'))
    within(exact[0, [0, n-1]]-cut.level, W_ERR, 'direct contacts')
    require(exact[0, :n].min() >= cut.level-W_ERR, 'graph outside component')
    require(np.count_nonzero(np.diff(np.signbit(exact[1, n:]), append=exact[1, n] < 0)) == 2,
            'rim sign check')
    for kind, edge in [('zero', line), ('rim', rim)]:
        curves.append(dict(**tag, curve=kind, xy_mm=(1000*A*np.stack((edge.x, edge.y)).T).tolist()))
    return result


def measure(section, scale, models, fd, tag, saved, curves, checks):
    groups = {}
    for origin in ('peak', 'line'):
        center = np.zeros(2)
        if origin == 'peak':
            center = (section.basis @ (section.peak()-section.origin))/A * [1, -1]
        rows = groups[origin] = {}
        for label, orders in RESOLUTIONS.items():
            name = label if label in SETTINGS else 'fine'
            ref = saved[(*tag.values(), origin, name)]
            level = ref['level']
            require(.24 < level/scale < .76 and ref['condition'] > .1 and ref['margin'] > 0
                    and ref['descent'] > .02, 'R339 component')
            cut = Partition(models.get(label, models['fine']), center, level, scale)
            row = cut.integrate(orders.angular, orders.radial)
            row.update(level=level, center_x=center[0], center_y=center[1])
            row['mean'] = ((row['tendency']+row['weight'])/row['flux']
                           - row['area_rate']/row['area'])
            row['saved_mean'] = row['mean']-ref['mean']
            for key, expected in dict(area=ref['area'], flux=ref['flux'],
                                      tendency=ref['stretch']+ref['flux_rate'],
                                      area_rate=ref['area_rate'], weight=ref['weight'],
                                      diffusion=ref['flux_rate']).items():
                row['saved_'+key] = row[key]-expected
            # The independent measurement need only vary with the offset.
            if label == 'fine' or label.startswith('divisor'):
                other = Partition(fd[orders.divisor], center, level, scale)
                check = other.integrate(96, 0, green=True)
                for key, value in check.items():
                    row['green_'+key] = value
            require(np.isfinite(list(row.values())).all(), 'nonfinite measurement')
            rows[label] = row
            if label == 'fine':
                entries = trace(section, cut, other, dict(**tag, origin=origin), curves)
                checks.append(dict(**tag, origin=origin, **entries))
                within(row['flux']-1e6*GAMMA*tag['fraction'], 1e-3*GAMMA, 'target')
                within(row['tendency']+row['weight']-row['diffusion'], .01, 'stretch balance')
                within(row['saved_mean'], FRACTIONAL, 'R345 mean')
                within(row['mean']-ref['interior_mean'], FRACTIONAL, 'R345 interior')
                within(row['mean']-ref['loop_mean'], FRACTIONAL, 'R345 loop')
    return groups


def charges(rows, key):
    main = rows['fine']
    floor = FLOORS[key]
    independent = 'green_'+key
    parts = dict(floor=floor, archive=within(main.get('saved_'+key, 0.), floor, 'R345 '+key),
                 green=within(main.get(independent, main[key])-main[key], floor, 'Green '+key))
    for axis, (_, middle) in AXES.items():
        field = independent if axis == 'divisor' and independent in main else key
        parts[axis] = within(main[field]-rows[f'{axis}_{middle}'][field], floor, axis+' '+key)
    return parts


def field_charges(report, key, area):
    """Use both positional bands and charge field uncertainty over the whole patch."""
    kind = key.split('_')[-1]
    split = key.startswith(('gain', 'loss'))
    i = dict(area=None, flux=0, gain=1, loss=1, tendency=1, rate=2, weight=3, diffusion=4)[kind]
    width = report['sensitivity'][i] if i is not None else 0.
    upper = report['maxima'][i]+width if i is not None else 1.
    rim = report['boundary']
    strip = report['sign'] if split else 0.
    return dict(rim=rim*upper, band=strip*(2*width if i == 1 else upper),
                integrand=(area+rim)*width)


def compare(groups, tag, report, previous, errors):
    main, other = (groups[k]['fine'] for k in ('peak', 'line'))
    values = {}
    for key, floor in FLOORS.items():
        shift = within(main[key]-other[key], floor, 'origin '+key)
        parts = {name: charges(rows, key) for name, rows in groups.items()}
        extra = field_charges(report, key, max(main['area'], other['area']))
        total = shift + max(fsum(p.values()) for p in parts.values()) + fsum(extra.values())
        values[key] = Reading(main[key], total)
        for origin, p in parts.items():
            errors.append(dict(**tag, origin=origin, quantity=key, **p, subtotal=fsum(p.values()),
                               shift=shift, **extra, total=total))
    area, flux = values['area'], values['flux']
    for key in ('area', 'flux'):
        share = values['gain_'+key]/values[key]
        values[key+'_share'] = share
        values[key+'_vs_half'] = share-Reading(.5, 0.)
    values['area_minus_flux'] = values['area_share']-values['flux_share']
    net = values['gain'] + values['loss']
    values['balance'] = net-values['tendency']
    values['parcel'] = net/flux
    values['reweight'] = values['weight']/flux-values['area_rate']/area
    values['marked'] = values['parcel']+values['reweight']
    values['mean_residual'] = values['marked']-Reading(float(previous['marked']),
                                                       float(previous['error_marked']))
    within(values['mean_residual'].value, FRACTIONAL, 'R345 mean using both signs')
    return values


def run(folder):
    saved, rates = inputs()
    folder.mkdir()
    control = controls()
    save_json(folder/'controls.json', control)
    curves, checks = [], []
    tables = dict(budgets=[], checks=checks, uncertainty=[], shares=[])
    singles = {}
    for gap in GAPS:
        mm = gap*1000
        isolated = Section(gap, False)
        scale = isolated.vorticity(isolated.origin[None])[0, 1]
        for case in ('isolated', 'pair'):
            section = Section(gap, case == 'pair')
            level_error = max(float(rates[mm, case, f]['error_level']) for f in FRACTIONS)
            models, fd, report = fields(section, scale, level_error)
            control['fields'].append(dict(gap_mm=mm, case=case, **report))
            save_json(folder/'controls.json', control)
            for f in FRACTIONS:
                tag = dict(gap_mm=mm, case=case, fraction=f)
                groups = measure(section, scale, models, fd, tag, saved, curves, checks)
                for name, group in groups.items():
                    for label, row in group.items():
                        tables['budgets'].append(dict(**tag, origin=name, resolution=label, **row))
                write_csv(folder/'budgets.csv', tables['budgets'])
                result = compare(groups, tag, report, rates[mm, case, f], tables['uncertainty'])
                tables['shares'].append(decisions(tag, result))
                if case == 'pair':
                    delta = {k: v-singles[mm, f][k] for k, v in result.items()}
                    tables['shares'].append(decisions(dict(tag, case='difference'), delta))
                else:
                    singles[mm, f] = result
                    if gap == GAPS[1]:
                        first = singles[1000*GAPS[0], f]
                        offsets = {k: within(result[k].value-first[k].value, floor, 'position '+k)
                                   for k, floor in FLOORS.items()}
                        control['isolated'].append(dict(fraction=f, **offsets))
                print(mm, case, f, result['area_share'], result['flux_share'], flush=True)
                save_json(folder/'controls.json', control)
                (folder/'curves.json').write_text(json.dumps(curves, allow_nan=False)+'\n')
                for name, data in tables.items():
                    write_csv(folder/(name+'.csv'), data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
