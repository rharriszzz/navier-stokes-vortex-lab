"""Rebuild the frozen R374 tables and verify the near-zero interaction independently."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from pathlib import Path

import numpy as np

from . import ring_slope_axes as axis, ring_slope_axes_check as study, ring_true_width as true
from .ring_average import SquareSource
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import TAU, TrigRim, quadrature
from .ring_mean_bound import coefficients
from .ring_mixed import FLOOR, H, ORDER
from .ring_mixed_check import cuts
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_slope_control import PRECISION, compare, decimal
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_width_bound import moments
from .ring_width_modes import combine

PHASES = ((.03125, .875), (.566, .999))


def fixture(power=3):
    center = np.array([.13, -.04])
    curve = TrigRim(center, -1, 1.1+.01*np.sin(3*np.arange(64)*TAU/64))
    source = SquareSource.sample(center, 12, lambda p: (p[:, ::-1]+.3)**power*p**7)
    return source, curve


def centered(source, curve, points, phase, order, independent):
    """Integrate only products of *two centered rows* at zero true width."""
    theta, w = quadrature(points, order)
    n = source.coefficients.shape[1]
    reference = axis.reference(n)[:, :, None, :]
    function = true.direct if independent else true.evaluate
    result = np.zeros(3)
    for i in range(0, len(theta), 128):
        s = slice(i, i+128)
        pos, c = coefficients(source, curve, theta[s], independent)
        (x, dx), (z, dz) = [function(t, 0., n)-reference for t in ((pos/H-phase) % 1.).T]
        def pair(left, right):
            return np.einsum('itk,tkl,jtl,t->ij', left, c, right, w[s], optimize=True)
        result += combine(pair(dx, z)+pair(x, dz))
    return result


def fixture_checks(source, curve, data, arcs):
    """Keep the raw comparison, separate integration error, and enforce the original radius."""
    exact, results = compare(source, curve, arcs, axis.reference(source.coefficients.shape[1]))
    control, integrations = [], []
    with localcontext() as ctx:
        ctx.prec = PRECISION
        for phase, (coarse, fine) in results.items():
            points = arcs[phase]
            for q, center in enumerate(exact):
                meta = dict(phase_x=phase[0], phase_z=phase[1], index=q)
                full, constant, x, z, mixed = fine[:, q]
                residual = full-x-z-center
                radius = decimal(data['radius'][q, 0])
                require(data['radius'][q, 0] == np.nextafter(data['mixed'][q, 0], np.inf),
                        'unexpected non-mixed term')
                change = sum(abs(coarse[:, q]-fine[:, q]))
                area_error = abs(constant-center)
                closure = abs(residual-mixed)
                bound = change+area_error+closure
                require(bound < D('1e-24'), 'reference precision')
                require(max(abs(mixed), abs(residual))+bound < radius, 'global mixed term')
                original = decimal(data['center'][q, 0])
                require(abs(center-original) < D('1e-10'), 'center integration')
                control.append(dict(**meta, center=center, original=original, shift=center-original,
                    full=full, x=x, z=z, mixed=mixed, residual=residual, radius=radius,
                    change=change, area_error=area_error, closure=closure, allowance=bound))
            for alternate in (True, False):
                for order in (8, 12, 16):
                    args = (source, curve, points, phase)
                    terms = axis.split(*args, order, alternate)
                    rate = true.split(*args, 0., order, alternate)[1]
                    interaction = centered(*args, order, alternate)
                    raw = rate-terms.sum(axis=0)
                    for q in range(3):
                        row = control[-3+q]
                        full, x, z, mixed = map(decimal, (rate[q], *terms[:, q], interaction[q]))
                        error = decimal(raw[q])-full+x+z
                        errors = dict(full_error=full-row['full'], x_error=x-row['x'],
                                      z_error=z-row['z'], rounding=error)
                        require(max(map(abs, errors.values())) < D('1e-10'), 'binary64 integration')
                        delta = decimal(raw[q])-row['original']
                        prediction = (row['residual']+row['shift']+errors['full_error']
                                      -errors['x_error']-errors['z_error']+error)
                        require(abs(delta-prediction) < D('1e-50'), 'error accounting')
                        require(abs(mixed)+row['allowance'] < row['radius'], 'local mixed term')
                        integrations.append(dict(phase_x=phase[0], phase_z=phase[1], index=q,
                            independent=alternate, order=order, raw_difference=delta,
                            raw_inside=data['lower'][q, 0] < raw[q] < data['upper'][q, 0],
                            mixed=mixed, radius=row['radius'], **errors))
    return control, integrations


def ring_checks(folder):
    """Retain every signed ring comparison and evaluate the λ=0 interaction a second way."""
    def table(name, column):
        with (folder/(name+'.csv')).open() as file:
            return [r for r in csv.DictReader(file) if float(r[column]) == 0]
    data = {(r['side'], r['origin'], int(r['index'])): r for r in table('remainder', 'true_index')}
    direct = {(r['side'], r['origin'], int(r['index']), r['site']): float(r['residual'])
              for r in table('reconstruction', 'lam')}
    require(len(data) == 12 and len(direct) == 36, 'point-width ring controls')
    refs = study.inputs()[0]
    rows = []
    for o in outlines(refs, study.LABEL, dict(geometry=[], direct=[])):
        source = SquareSource.release(o.center, ORDER, o.labs[FINE.source])
        for origin in ORIGINS:
            curve = o.curves[origin, 'fine']
            cache = AxisCuts()
            for site, phase in study.SITES.items():
                points = cuts(curve, phase, cache)
                a, b = [centered(source, curve, points, phase, 12, alt) for alt in (False, True)]
                for q in range(3):
                    key = (o.side, origin, q)
                    center, radius = (float(data[key][k]) for k in ('center', 'radius'))
                    value = direct[*key, site]-center
                    error = within([a[q]-b[q], a[q]-value, b[q]-value], FLOOR, 'ring integration')
                    within([a[q], b[q], value], radius, 'ring interaction')
                    rows.append(dict(**o.meta(), origin=origin, site=site, index=q, radius=radius,
                        reconstructed=value, centered=a[q], independent=b[q], discrepancy=error))
    require(len(rows) == 36, 'missing centered integral')
    return rows


def verify(folder):
    source, curve = fixture()
    data = axis.remainder(moments(source, curve, 2048))
    arcs = {phase: cuts(curve, phase, AxisCuts()) for phase in PHASES}
    control, integrations = fixture_checks(source, curve, data, arcs)
    rings = ring_checks(folder)
    for name, rows in [('fixture', control), ('integration', integrations), ('centered', rings)]:
        write_csv(folder/(name+'.csv'), rows)
        print(name, len(rows), 'controls verified', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    destination = parser.parse_args().directory
    study.run(destination)
    verify(destination)
