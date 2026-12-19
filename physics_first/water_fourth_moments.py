"""R337. Exact checks on compact variations, before any wave comparison."""
from fractions import Fraction as F
import json

import numpy as np

from . import isobar_budget_check as states, isobar_moments as moments
from . import isobar_moments_check as cases, isobar_pair, water_fourth as op
from .cell_energy import incoming, power, share
from .disk_circulation import Edges
from .flux_work import face_means
from .pressure_work_check import ROOT, P0
from .water_translation import Isobar


def translate(a: Isobar, speeds, pressure, h) -> isobar_pair.Translation:
    """R294 storage at uniform velocity. Use each actual mass cut on dual volumes."""
    def cuts(column):
        return Edges(*(w*op.face(column, 1-i) for i, w in enumerate(speeds)))

    mass, internal = cuts(a.rho), cuts(a.rho*a.s)
    stored = Edges(*(w*r for w, r in zip(speeds, face_means(a.rho))))
    dual = tuple(Edges(*(face_means(f)[i] for f in mass)) for i in (0, 1))
    momentum = tuple(Edges(*(w*f for f in row)) for w, row in zip(speeds, dual))
    dr = incoming(mass, h)
    dm = Edges(*(incoming(f, h) for f in momentum))
    dk = power(speeds, dm, dr)
    kinetic = Edges(*(share([w*w*row[j]/2 for w, row in zip(speeds, dual)]) for j in (0, 1)))
    total = Edges(*(k+b+w*pressure for k, b, w in zip(kinetic, internal, speeds)))
    dh = incoming(total, h)
    dp = a.pr*dr+a.pe*(dh-dk-a.s*dr)/a.rho
    return isobar_pair.Translation(stored, mass, internal, dual, momentum, kinetic, total,
                                   dr, dm, dk, dh, dp)


def audit(a, field, outside, speeds, h):
    """Independent finite receipts, plus the mean and staggered kinetic splits."""
    rho0, s0 = outside
    kinetic = sum(w*w for w in speeds)/2
    base = [w*rho0 for w in speeds]

    def receipts(rate, cuts, exterior):
        moments.margin(rate, F(0))
        if rate.sum() or np.any(rate != moments.deposit(cuts, exterior, h)):
            raise ValueError('finite deposit or inventory')

    for col, value in zip((a.rho, a.s), outside):
        moments.margin(col, value)
    receipts(field.dr, field.mass, base)
    dj = field.dh-field.dk
    receipts(dj, field.internal, [s0*f for f in base])
    receipts(field.dk, field.kinetic, [kinetic*f for f in base])
    total0 = [(s0+kinetic)*f+w*P0 for f, w in zip(base, speeds)]
    receipts(field.dh, field.total, total0)
    mean_flux = Edges(*(kinetic*f+g+w*P0 for f, g, w in
                        zip(field.mass, field.internal, speeds)))
    receipts(dj+kinetic*field.dr, mean_flux, total0)
    for col, rate in ((a.rho, field.dr), (a.rho*a.s, dj)):
        direct = sum(op.direct(col, w, h, 1-i) for i, w in enumerate(speeds))
        if np.any(direct != rate):
            raise ValueError('four-offset rate')

    for i, w in enumerate(speeds):
        moments.margin(field.stored[i], base[i])
        dface = face_means(field.dr)[i]
        receipts(dface, field.dual[i], base)
        receipts(field.dm[i], field.momentum[i], [w*f for f in base])
        if (np.any(field.stored[i] != w*face_means(a.rho)[i])
                or np.any(field.dm[i] != w*dface)):
            raise ValueError('momentum storage or uniform acceleration')
        if np.any(field.total[i]-field.kinetic[i]-field.internal[i] != w*P0):
            raise ValueError('absolute pressure work')
    expected = sum(w*w*(np.roll(field.dr, 1, 1-i)+2*field.dr+np.roll(field.dr, -1, 1-i))/8
                   for i, w in enumerate(speeds))
    if np.any(expected != field.dk):
        raise ValueError('staggered kinetic split')


def group(inputs, speeds, h, archived, water):
    outside = inputs.rho[2], inputs.s[2]
    results = {}
    for label in cases.CASES:
        a, w = cases.pattern(inputs, speeds, label)
        if label == 'translated':
            a = Isobar(*(np.pad(col, 2, constant_values=values[2])
                         for col, values in zip(a, inputs)))
        field = translate(a, w, P0, h)
        audit(a, field, outside, w, h)
        result = moments.measure(a.rho, field, outside[0], w, h)
        shifted = moments.measure(a.rho, field, outside[0], w, h, (7*h/3, -5*h/4))
        if result != shifted or result.error != (0, 0) or result.torque:
            raise ValueError('first moments, origin or torque')
        if label == 'horizontal':
            cases.check_seams(a, w, h, translate, field)
            failed = isobar_pair.assemble(a, w, P0, h)
            counter = moments.measure(a.rho, failed, outside[0], w, h)
            if not counter.torque:
                raise ValueError('missing R323 counterexample')
            results['rejected_torque'] = str(counter.torque)
        # The scalar pressure response is outside this mechanical comparison.
        record = result._asdict()
        record.pop('pressure_peak')
        encode = float if water else str
        original = archived['centered'][label]
        for key, val in record.items():
            if json.loads(json.dumps(val, default=encode)) != original[key]:
                raise ValueError(f'R323 centered {label} {key}')
        results[label] = record
    saved = archived['coupled']['horizontal']['torque']
    if (float(counter.torque) if water else str(counter.torque)) != saved:
        raise ValueError('changed R323 rejected torque')
    return results


def verify():
    saved = json.loads((ROOT/'r323/controls.json').read_text())
    cubic = group(states.polynomial(3), (F(1), F(1, 2)), F(1), saved['exact']['cubic'], False)
    liquid, _, _ = states.water_states()
    water = group(liquid, states.SPEEDS, F(1, 100), saved['water'], True)
    return json.loads(json.dumps(dict(cubic=cubic, water=water), default=str))
