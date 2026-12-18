"""R310 exact moments and manufactured waves. All quantities are nondimensional."""
import argparse
from fractions import Fraction
import json
from math import log2
from pathlib import Path

import numpy as np

from . import pressure_circulation as op
from .disk_circulation import Edges, curl, gradient

GRIDS = (32, 64, 128, 256)
HALO = 2
TOL = 2e-11
OBLIQUE = (2, 1, '0.37')
PRESSURE = (3, -1, '-0.41')
ROTATION = ((1, 2, '0.23'), (4, -1, '1.17'))
RATIOS = (0, 1, 100, 10000)
SIGN_LIMIT = 1e-6
MAP_CASE = (64, 10000, 1)


def check(label, residual, bound=TOL):
    maximum = np.max(abs(residual))
    if not maximum <= bound:
        raise ValueError(f'{label} residual {maximum} exceeds {bound}')
    return float(maximum)


def power_mean(t, h, degree):
    """Exact centered segment mean, also for Fraction arrays."""
    power = degree+1
    return ((t+h/2)**power - (t-h/2)**power)/(power*h)


def monomial(t, h, i, j):
    """Stored means for (x^i y^j, x^i y^j) on a vertex axis t."""
    mid = (t[1:]+t[:-1])/2
    return Edges(np.outer(power_mean(t, h, j), mid**i),
                 np.outer(mid**j, power_mean(t, h, i)))


def moments():
    """Check every moment against the exact perimeter, and G against A grad."""
    rows, examples = [], []
    h = Fraction(1)
    t = np.array([Fraction(i, 2) for i in (-3, -1, 1, 3)])
    for degree in range(5):
        for i in range(degree+1):
            j = degree-i
            faces = monomial(t, h, i, j)
            zero = np.full_like(faces.x, Fraction(0))  # Integer zero divided by 24 gives float.
            pair = Edges(faces.x, zero.T), Edges(zero, faces.y)
            target = (-power_mean(0, h, i)*((h/2)**j-(-h/2)**j),
                      power_mean(0, h, j)*((h/2)**i-(-h/2)**i))
            for component, e, true in zip('uv', pair, target):
                original = curl(e, h)[1, 1]
                value = op.reconstructed(e, h).item()
                if not isinstance(value, Fraction) or value != true:
                    raise ValueError(f'failed {component} moment {i}, {j}')
                rows.append(dict(component=component, i=i, j=j, true=str(true),
                                 original_error=str(original-true), reconstructed_error=str(value-true)))
    for h in (Fraction(1), Fraction(1, 2)):
        for i, j, sign in ((3, 1, -1), (1, 3, 1)):
            p = np.outer((t*h)**j, (t*h)**i)
            grid = gradient(p, h)
            exact = Edges(i*monomial(t*h, h, i-1, j).x, j*monomial(t*h, h, i, j-1).y)
            values = [curl(grid, h)[1, 1], op.reconstructed(grid, h).item(),
                      curl(exact, h)[1, 1], op.reconstructed(exact, h).item()]
            if values != [0, sign*h*h/2, -sign*h*h/2, 0]:
                raise ValueError(f'failed quartic pressure at h={h}')
            examples.append(dict(i=i, j=j, h=str(h), C_G=str(values[0]), B_G=str(values[1]),
                                 C_Agrad=str(values[2]), B_Agrad=str(values[3])))
    return dict(moments=rows, pressure=examples)


class Wave:
    """Unit-amplitude sine on a padded square, either parallel or normal to k."""

    def __init__(self, n, mode, dtype=float):
        self.h = h = dtype(1)/n
        self.t = np.arange(-HALO, n+HALO+1, dtype=dtype)*h
        self.m = (self.t[:-1]+self.t[1:])/2
        tau = 2*np.arccos(dtype(-1))
        self.x, self.y = tau*mode[0], tau*mode[1]
        self.K = np.hypot(self.x, self.y)
        self.phase = dtype(mode[2])
        zx, zy = self.x*h/2, self.y*h/2
        self.sx, self.sy = np.sin(zx)/zx, np.sin(zy)/zy
        self.d = (np.sin(zx)**2-np.sin(zy)**2)/6
        self.center = np.cos(self.angle(self.m, self.m))[HALO:-HALO, HALO:-HALO]

    def angle(self, x, y):
        return self.x*x[None, :] + self.y*y[:, None] + self.phase

    def direction(self, rotated):
        return (-self.y/self.K, self.x/self.K) if rotated else (self.x/self.K, self.y/self.K)

    def pressure(self, ratio=1):
        potential = -ratio*np.cos(self.angle(self.t, self.t))/self.K
        return gradient(potential, self.h)

    def faces(self, rotated):
        a, b = self.direction(rotated)
        return Edges(a*self.sy*np.sin(self.angle(self.m, self.t)),
                     b*self.sx*np.sin(self.angle(self.t, self.m)))

    def perimeter(self, rotated, *, direct=False):
        """Analytic integrals along the four actual sides, without face samples."""
        a, b = self.direction(rotated)
        angle = self.angle(self.t, self.t)
        if direct:
            c = np.cos(angle)
            horizontal = a*(c[:, :-1]-c[:, 1:])/self.x
            vertical = b*(c[:-1, :]-c[1:, :])/self.y
        else:
            # Evaluate cos(theta)-cos(theta+step) from one endpoint.
            def difference(theta, step):
                return 2*np.cos(theta)*np.sin(step/2)**2 + np.sin(theta)*np.sin(step)
            horizontal = a*difference(angle[:, :-1], self.x*self.h)/self.x
            vertical = b*difference(angle[:-1, :], self.y*self.h)/self.y
        integral = horizontal[:-1] + vertical[:, 1:] - horizontal[1:] - vertical[:, :-1]
        return integral[HALO:-HALO, HALO:-HALO]/self.h**2

    def area(self, rotated):
        return (self.K if rotated else 0)*self.sx*self.sy*self.center

    def prediction(self, source):
        """Signed C and B from the symbols of the averages and differences."""
        a, b = self.direction(source == 'rotation')
        sx, sy = self.sx, self.sy
        u, v = (a*sx, b*sy) if source == 'pressure' else (a*sy, b*sx)
        right = self.x*sx*v
        top = self.y*sy*u
        return dict(original=(right-top)*self.center,
                    reconstructed=((1+self.d)*right-(1-self.d)*top)*self.center)


def measure(faces, h):
    return dict(original=curl(faces, h)[HALO:-HALO, HALO:-HALO],
                reconstructed=op.reconstructed(faces, h)[1:-1, 1:-1])


def errors(values, previous, floor=TOL):
    result = dict(rms=float(np.sqrt(np.mean(values**2))), max_abs=float(np.max(abs(values))))
    for key in ('rms', 'max_abs'):
        if previous and min(previous[key], result[key]) > floor:
            result[key+'_order'] = log2(previous[key]/result[key])
    return result


def compatibility():
    if np.finfo(np.longdouble).nmant <= np.finfo(float).nmant:
        raise ValueError('need wider precision for the endpoint control')
    report = moments()
    report.update(mode=OBLIQUE, halo=HALO, tolerance=TOL, waves=[])
    previous = {}
    for n in GRIDS:
        wave = Wave(n, OBLIQUE)
        wide = Wave(n, OBLIQUE, np.longdouble)
        for source, faces in [('pressure', wave.pressure()), ('gradient', wave.faces(False)),
                              ('rotation', wave.faces(True))]:
            rotated = source == 'rotation'
            reference = wave.perimeter(rotated)
            row = dict(n=n, source=source, first_true=float(reference[0, 0]),
                       area_error=check('area', reference-wave.area(rotated)))
            naive = wave.perimeter(rotated, direct=True)
            row['direct_float64_area_error'] = float(np.max(abs(naive-wave.area(rotated))))
            direct = wide.perimeter(rotated, direct=True)
            row['wide_endpoint_error'] = check('endpoint', reference-direct)
            predicted = wave.prediction(source)
            for name, values in measure(faces, wave.h).items():
                symbol = check('wave '+name, values-predicted[name])
                if source == 'pressure' and name == 'original':
                    check('telescoping', values)
                error = values-reference
                prior = previous.get((source, name))
                stats = errors(error, prior)
                stats.update(first_error=float(error[0, 0]), symbol_error=symbol)
                if prior and (source, name) != ('pressure', 'original'):
                    order = 4 if name == 'reconstructed' and source != 'pressure' else 2
                    check('order', stats.get('rms_order', 0)-order, .15)
                previous[source, name] = row[name] = stats
            report['waves'].append(row)
    return report


def scaled(faces, factor):
    return Edges(factor*faces.x, factor*faces.y)


def vector_rms(faces):
    """One bottom and one left edge per measured cell, without double counting."""
    u = faces.x[HALO:-HALO-1, HALO:-HALO]
    v = faces.y[HALO:-HALO, HALO:-HALO-1]
    return np.sqrt(np.mean(u*u+v*v))


def sign_class(values):
    return np.where(abs(values) <= SIGN_LIMIT, 0, np.sign(values))


def sign_counts(truth, values):
    true, measured = sign_class(truth), sign_class(values)
    wrong = true*measured < 0
    return dict(wrong=int(wrong.sum()), false_positive=int((wrong & (true < 0)).sum()),
                false_negative=int((wrong & (true > 0)).sum()),
                unresolved=int(((true == 0) | (measured == 0)).sum()),
                false_signal=int(((true == 0) & (measured != 0)).sum()))


def strongest_reversal(truth, values, estimates):
    wrong = sign_class(truth)*sign_class(values) < 0
    if not wrong.any():
        return None
    index = np.unravel_index(np.argmax(abs(truth)*wrong), truth.shape)
    j, i = map(int, index)
    return dict(i=i, j=j, true=float(truth[index]),
                **{key: float(arr[index]) for key, arr in estimates.items()})


class Mixture:
    """Independent pressure and rotational modes at one grid size and precision."""

    def __init__(self, n, dtype):
        self.p = Wave(n, PRESSURE, dtype)
        self.r = tuple(Wave(n, mode, dtype) for mode in ROTATION)
        first, second = (w.faces(True) for w in self.r)
        self.faces = scaled(scaled(first, 2)+second, 1/np.sqrt(dtype(5)))
        a, b = (w.perimeter(True) for w in self.r)
        self.truth = (2*a+b)/np.sqrt(dtype(5))

    def estimates(self, ratio, sign):
        pressure = self.p.pressure(ratio)
        total = pressure + scaled(self.faces, sign)
        values = measure(total, self.p.h)
        values['separated'] = op.separated(total, pressure, self.p.h)[1:-1, 1:-1]
        sampled_ratio = float(vector_rms(pressure)/vector_rms(self.faces)) if sign else None
        return values, sampled_ratio

    def symbols(self):
        p = self.p.prediction('pressure')
        a, b = (wave.prediction('rotation') for wave in self.r)
        r = {key: (2*a[key]+b[key])/np.sqrt(5.) for key in a}
        p['separated'] = p['original']
        r['separated'] = r['reconstructed']
        return p, r

    def reference_checks(self, wide):
        result = []
        for wave, other, rotation in zip((self.p, *self.r), (wide.p, *wide.r), (False, True, True)):
            perimeter = wave.perimeter(rotation)
            direct = other.perimeter(rotation, direct=True)
            result.append(dict(area=check('area', perimeter-wave.area(rotation)),
                               endpoint=check('wide perimeter', perimeter-direct)))
        check('wider truth', self.truth-wide.truth)
        check('truth sign', sign_class(self.truth)-sign_class(wide.truth), 0.)
        return result


def summarize(truth, estimates, wide, predictions, baseline, leakage, previous, limit, roundoff):
    row = {}
    for name, field in estimates.items():
        stats = errors(field-truth, previous.get(name), limit)
        stats.update(sign_counts(truth, field))
        stats['example'] = strongest_reversal(truth, field, estimates)
        stats['symbol_error'] = check(name+' prediction', field-predictions[name], limit)
        stats['precision_error'] = check(name+' precision', field-wide[name], limit)
        check(name+' signs', sign_class(field)-sign_class(wide[name]), 0.)
        change = field-baseline[name]
        stats['superposition_error'] = check(name+' superposition', change-leakage[name], roundoff)
        stats['pressure_change'] = errors(change, previous.get(name, {}).get('pressure_change'), limit)
        stats['pressure_sensitive'] = stats['pressure_change']['max_abs'] > roundoff
        row[name] = stats
    return row


def mixtures():
    report = dict(pressure=PRESSURE, rotation=ROTATION, ratios=RATIOS, sign_limit=SIGN_LIMIT,
                  wider_bits=int(np.finfo(np.longdouble).nmant+1), grids=[])
    previous, maps = {}, {}
    for n in GRIDS:
        case = Mixture(n, float)
        wide = Mixture(n, np.longdouble)
        grid = dict(n=n, references=case.reference_checks(wide), cases=[])
        p, r = case.symbols()
        zero = {name: np.zeros_like(case.truth) for name in p}
        baseline = {0: zero}
        for ratio in RATIOS:
            limit = TOL*max(1, ratio)
            roundoff = 64*float(np.finfo(float).eps)*n*max(1, ratio)
            leakage = zero
            for sign in ((0, 1, -1) if ratio else (1, -1)):
                values, sampled_ratio = case.estimates(ratio, sign)
                repeat, _ = wide.estimates(ratio, sign)
                if not sign:
                    check('telescoping', values['original'], limit)
                    leakage = values
                if not ratio:
                    baseline[sign] = values
                predictions = {k: ratio*p[k]+sign*r[k] for k in p}
                methods = summarize(sign*case.truth, values, repeat, predictions, baseline[sign],
                                    leakage, previous.get((ratio, sign), {}), limit, roundoff)
                if (n, ratio, sign) == MAP_CASE:
                    fields = dict(true=sign*case.truth, **values)
                    maps = {key: sign_class(a).astype(np.int8) for key, a in fields.items()}
                previous[ratio, sign] = methods
                grid['cases'].append(dict(ratio=ratio, sign=sign, sampled_ratio=sampled_ratio,
                                          precision_limit=limit, roundoff=roundoff, methods=methods))
        report['grids'].append(grid)
    report.update(map_case=MAP_CASE, stop='static comparison complete')
    return report, maps


def save(path, report):
    path.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')


def main(output):
    output.mkdir(parents=True)
    save(output/'compatibility.json', compatibility())
    print('exact and wave controls passed', flush=True)
    report, maps = mixtures()
    save(output/'mixtures.json', report)
    np.savez_compressed(output/'signs.npz', **maps)
    print('static comparison complete')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    main(parser.parse_args().output)
