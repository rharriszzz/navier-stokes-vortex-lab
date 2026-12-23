"""R345 release comparison, analytic controls and absolute sensitivities."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .ring_contour_check import FINE, VARIATIONS, resolved
from .ring_exchange_check import SETTINGS, inputs as archive
from .ring_radius import A, FRACTIONS, GAMMA, GAPS, NU, Section, require, within
from .ring_radius_check import DiffusingColumn, EVIDENCE, read, save_json
from .ring_spin import FLOORS, MM2, Reading, discrepancies, measure, peak_budget
from .ring_thresholds import write_csv


class StretchColumn(DiffusingColumn):
    """Uniform axial strain plus the Gaussian velocity at one instant."""
    def __init__(self, strain):
        self.matrix = strain*np.diag([-.5, 1., -.5])

    def velocity(self, p):
        return super().velocity(p) + p @ self.matrix

    def state(self, p):
        u, jac, w, lap, grad = super().state(p)
        return u, jac + self.matrix, w, lap, grad


def controls():
    results = []
    for strain in (0., 2.):
        column = StretchColumn(strain)
        for f in FRACTIONS:
            row = measure(column, column.origin, f, GAMMA/(np.pi*A**2), FINE)
            discrepancies(row, f)
            z = -np.log1p(-f)
            area = MM2*np.pi*A*A*z
            flux = MM2*GAMMA*f
            rate = -MM2*4*NU/A**2*GAMMA*z*(1-f)
            expected = dict(area=area, flux=flux, level=GAMMA*(1-f)/(np.pi*A**2),
                            flux_rate=rate, area_rate=-strain*area)
            for key, value in expected.items():
                within(row[key]-value, FLOORS[key], 'column '+key)
            within(row['stretch']-strain*flux, FLOORS['flux_rate'], 'column stretch')
            within(row['weight']+strain*flux, FLOORS['flux_rate'], 'column weights')
            exact = rate/flux + strain
            for key in ('mean', 'loop_mean', 'interior_mean'):
                within(row[key]-exact, 5e-5, 'column '+key)
            results.append(dict(fraction=f, strain=strain, expected=expected,
                                exact_mean=exact, **row))
    return dict(columns=results, isolated_position_errors=[])


def inputs():
    for line in (EVIDENCE/'r345/inputs.sha256').read_text().splitlines():
        digest, path = line.split()
        require(sha256(Path(path).read_bytes()).hexdigest() == digest, path)
    budgets, fixed = archive()
    exchange = {(float(r['gap_mm']), r['case'], float(r['fraction'])): r
                for r in read('r344/rates.csv')}
    require(len(exchange) == 18, 'missing exchange rates')
    peaks = json.loads((EVIDENCE/'r338/controls.json').read_text())['release']
    return budgets, fixed, exchange, peaks


def charges(rows, fraction, saved_peak):
    main = rows['fine']
    independent = discrepancies(main, fraction)
    peak_error = main['peak_rate'] - saved_peak*main['peak']
    within(peak_error/main['peak'], 1e-5, 'R338 peak')
    independent['peak_rate'] += abs(peak_error)
    results = {}
    for key, floor in FLOORS.items():
        parts = dict(floor=floor, independent=independent[key],
                     drift=main.get('drift_'+key, 0.), archive=abs(main.get('saved_'+key, 0.)))
        for axis, (_, mid) in VARIATIONS.items():
            field = key
            if axis == 'divisor':
                field = 'loop_viscous' if key == 'flux_rate' else key
            other = rows[f'{axis}_{mid}']
            if key == 'peak_rate':
                prefix = 'fd_' if axis == 'divisor' else ''
                change = sum(abs(other[prefix+k]-main[prefix+k])
                             for k in ('peak_stretch', 'peak_viscous'))
            else:
                change = other[field]-main[field]
            parts[axis] = within(change, floor, 'last '+axis+' '+key)
        results[key] = dict(**parts, subtotal=sum(parts.values()))
    return results


def summarize(groups, tag, saved_peak, errors):
    panels = {origin: charges(rows, tag['fraction'], saved_peak) for origin, rows in groups.items()}
    main, other = (groups[k]['fine'] for k in ('peak', 'line'))
    result = {}
    for key, floor in FLOORS.items():
        shift = within(main[key]-other[key], floor, 'origin '+key)
        error = shift + max(p[key]['subtotal'] for p in panels.values())
        for origin, panel in panels.items():
            errors.append(dict(**tag, origin=origin, quantity=key, **panel[key],
                               shift=shift, total=error))
        result[key] = Reading(main[key], error)
    return result


def compare(values, fixed, exchange):
    """Compute each ratio before differencing releases. Keep both crossing errors."""
    def prior(row, key):
        return Reading(float(row[key]), float(row['error_'+key]))

    area, flux = values['area'], values['flux']
    loss = values['flux_rate']/flux
    squeeze = -values['area_rate']/area
    marked = loss + squeeze
    peak = values['peak_rate']/values['peak']
    contour = -prior(fixed, 'area_rate_mm2_s')/area
    net = prior(exchange, 'entry') - prior(exchange, 'exit')
    inferred = -values['level']*net
    water = prior(exchange, 'water')
    exchange_mean = inferred/flux - water/area
    residuals = dict(flux_residual=values['flux_rate']-inferred,
                     area_residual=values['area_rate']-water,
                     mean_residual=marked-exchange_mean)
    within(residuals['flux_residual'].value, FLOORS['flux_rate'], 'R344 flux')
    within(residuals['area_residual'].value, FLOORS['area_rate'], 'R344 area')
    within(residuals['mean_residual'].value, 5e-5, 'R344 mean')
    return dict(**values, initial=flux/area, circulation=loss, squeeze=squeeze,
                marked=marked, local=peak, fixed=contour, minus_peak=marked-peak,
                minus_fixed=marked-contour, inferred_flux=inferred, exchange_mean=exchange_mean,
                **residuals)


def decisions(tag, values):
    record = tag.copy()
    for name, reading in values.items():
        record[name] = reading.value
        record['error_'+name] = reading.error
        record['sign_'+name] = resolved(reading.value, reading.error)
    return record


def run(folder: Path):
    budgets, fixed, exchange, peaks = inputs()
    folder.mkdir()
    checks = controls()
    save_json(folder/'controls.json', checks)
    logs = dict(budgets=[], uncertainty=[], rates=[])
    singles = {}
    for gap in GAPS:
        mm = 1000*gap
        isolated = Section(gap, False)
        scale = isolated.vorticity(isolated.origin[None])[0, 1]
        for paired, case in enumerate(('isolated', 'pair')):
            peak = peaks[str(int(mm))][case]['peak_net']
            for f in FRACTIONS:
                tag = dict(gap_mm=mm, case=case, fraction=f)
                groups = {}
                for origin in ('peak', 'line'):
                    rows = groups[origin] = {}
                    for label, orders in SETTINGS.items():
                        section = Section(gap, paired, orders.source)
                        center = section.peak() if origin == 'peak' else section.origin
                        row = measure(section, center, f, scale, orders)
                        row.update(peak_budget(section, orders.divisor))
                        ref = budgets[mm, paired, f, origin, label]
                        row.update(saved_area=row['area']-ref['area_mm2'],
                                   saved_flux=row['flux']-MM2*ref['flux'],
                                   saved_level=row['level']-ref['level_s'])
                        require(np.isfinite(list(row.values())).all(), 'nonfinite budget')
                        rows[label] = row
                        logs['budgets'].append(dict(**tag, origin=origin, resolution=label, **row))
                        if label == 'fine':
                            write_csv(folder/'budgets.csv', logs['budgets'])
                            discrepancies(row, f)
                            for key in ('area', 'flux', 'level'):
                                within(row['saved_'+key], FLOORS[key], 'R339 '+key)
                values = summarize(groups, tag, peak, logs['uncertainty'])
                key = mm, case, f
                result = compare(values, fixed[key], exchange[key])
                logs['rates'].append(decisions(tag, result))
                if paired:
                    other = singles[mm, f]
                    delta = {k: v-other[k] for k, v in result.items()}
                    logs['rates'].append(decisions(dict(tag, case='difference'), delta))
                else:
                    singles[mm, f] = result
                    if gap == GAPS[1]:
                        first = singles[1000*GAPS[0], f]
                        errors = {k: within(values[k].value-first[k].value, floor, 'position '+k)
                                  for k, floor in FLOORS.items()}
                        checks['isolated_position_errors'].append(dict(fraction=f, **errors))
                print(mm, case, f, result['marked'], flush=True)
                save_json(folder/'controls.json', checks)
                for name, data in logs.items():
                    write_csv(folder/(name+'.csv'), data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
