"""Reconstruct the nine R349 releases and compare zeros for seven geometries."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .ring_contour_check import resolved
from .ring_onset import BAND, REFERENCE, Budget, comparison, derivatives, peak_terms
from .ring_radius import FRACTIONS, require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection
from .ring_sensitivity_check import OFFSETS, SPLIT, inputs
from .ring_thresholds import write_csv

PEAK_FLOOR = 1e-6
AREA_FLOOR = 2e-5
SOURCES = (128, 256, 512)


def load_inputs():
    lines = (EVIDENCE/'r350/inputs.sha256').read_text().splitlines()
    require(len(lines) == len(set(lines)) == 21, 'incomplete manifest')
    for line in lines:
        expected, name = line.split()
        require(sha256(Path(name).read_bytes()).hexdigest() == expected, name)
    cases = inputs()
    archived = json.loads((EVIDENCE/'r349/controls.json').read_text())
    for name, (case, _) in cases.items():
        expected = dict(**asdict(case), **case.bounds())
        require(all(archived['geometry'][name][k] == v for k, v in expected.items()), 'geometry')
        gamma = case.gamma*1e6
        target = {'gamma_low': BAND[0], 'gamma_high': BAND[1]}.get(name, REFERENCE)
        within(gamma-target, 1e-9, 'strength')
    shapes = {(case.gap, case.core, case.tilt) for case, _ in cases.values()}
    require(len(shapes) == 7, 'expected seven geometries')
    return cases, {k: v['pair'] for k, v in archived['peaks'].items()}


def area_budgets(cases):
    rows = {(r['release'], float(r['fraction'])): r for r in read('r349/budgets.csv')
            if (r['case'], r['origin'], r['resolution']) == ('pair', 'peak', 'fine')}
    rates = {(r['release'], float(r['fraction'])): r for r in read('r349/rates.csv')
             if r['case'] == 'pair'}
    parts = {}
    for r in read('r349/uncertainty.csv'):
        if r['case'] == 'pair':
            group = parts.setdefault((r['release'], float(r['fraction'])), {})
            group[r['origin'], r['term']] = np.array([float(r[k]) for k in SPLIT])
    result = {}
    for key, row in rows.items():
        costs = parts[key]
        require(len(costs) == 17, 'missing area charges')
        totals = []
        for origin in ('peak', 'line'):
            require(np.all(costs[origin, 'floor'] == AREA_FLOOR), 'area floor')
            totals.append(sum(v for (o, _), v in costs.items() if o == origin))
        errors = costs['both', 'origin_shift'] + np.maximum(*totals)
        for k, error in zip(SPLIT, errors, strict=True):
            require(row[k] == rates[key][k], 'area component')
            within(error-float(rates[key]['error_'+k]), 1e-18, 'area error')
        gamma = cases[key[0]][0].gamma*1e6
        result[key] = Budget(*(float(row[k]) for k in SPLIT), *map(float, errors), gamma)
    require(len(result) == 27, 'incomplete area budgets')
    return result, rates


def peak_budget(case, original, prior):
    sources = []
    for count, rate in zip(SOURCES, prior['source_peak_s'], strict=True):
        section = FacingSection(case, True, count)
        point = section.peak[None]
        offset = section.basis @ (section.peak-section.origin)/case.core
        within(offset-prior['offset_a'], 1e-6, 'R349 peak coordinates')
        terms, w = peak_terms(section, point)
        within(terms.sum()-rate, PEAK_FLOOR, 'R349 source')
        sources.append(dict(count=count, offset_a=offset.tolist(), w_s=w, terms_s=terms.tolist()))

    # Re-evaluate the release archive's position to charge the coordinate discrepancy.
    old = np.array([float(original[k]) for k in ('peak_radial_a', 'peak_second_a')])
    within(offset-old, 1e-6, 'original peak coordinates')
    within(w/float(original['peak_omega'])-1, 1e-9, 'original peak magnitude')
    old_terms, _ = peak_terms(section, (section.origin+case.core*(old @ section.basis))[None])
    change = abs(terms-sources[-2]['terms_s'])
    within(change, PEAK_FLOOR, 'source refinement')
    errors = dict(floor=np.full(2, PEAK_FLOOR), source=change, position=abs(old_terms-terms))
    require(float(original['peak_net']) == prior['saved_peak_s'], 'peak archive')
    for key, saved in [('preparation', prior['saved_peak_s']), ('r349', prior['rates_s'][1])]:
        discrepancy = within(terms.sum()-saved, PEAK_FLOOR, 'saved peak total')
        errors[key] = np.full(2, discrepancy)

    fd = np.array([derivatives(section, point, case.core/d) for d in OFFSETS])
    within(fd-terms, .02, 'independent peak coefficients')
    within(fd[:, 0].sum(axis=1)-prior['fd_peak_s'], PEAK_FLOOR, 'R349 differences')
    for i, order in enumerate((2, 4)):
        errors[f'fd{order}'] = abs(fd[-1, i]-terms)
        errors[f'step{order}'] = abs(fd[-1, i]-fd[-2, i])
    total = sum(errors.values())
    require(total.sum() >= prior['error_s'], 'previous peak uncertainty missed')
    budget = Budget(*map(float, terms), *map(float, total), case.gamma*1e6)
    checks = dict(sources=sources, original_offset_a=old.tolist(), original_position_s=old_terms.tolist(),
                  divisors=OFFSETS, second_s=fd[:, 0].tolist(), fourth_s=fd[:, 1].tolist(),
                  charges_s={k: v.tolist() for k, v in errors.items()})
    return budget, checks


def reconstruct(base, measured, saved, sign, floor):
    """Use the 3600 coefficients even for the two nominal strength checks."""
    gamma = measured.reference
    value, error = base.at(gamma)
    flow_difference = base.flow*(gamma/base.reference)-measured.flow
    viscous_difference = base.viscous-measured.viscous
    within([flow_difference, viscous_difference, value-saved], floor, 'strength scaling')
    require(resolved(value, error) == sign, 'release sign')
    zero, other = base.zero(), measured.zero()
    within(zero.value-other.value, zero.error+other.error, 'strength zero')
    return dict(value=value, error=error, sign=sign, saved=saved, flow_delta=flow_difference,
                viscous_delta=viscous_difference, zero=other.value, zero_error=other.error)


def run(folder: Path):
    cases, prior = load_inputs()
    areas, rates = area_budgets(cases)
    folder.mkdir()
    checks, peaks = {}, {}
    for name, (case, original) in cases.items():
        peaks[name], checks[name] = peak_budget(case, original, prior[name])
        save_json(folder/'checks.json', checks)
    nominal = checks['nominal']['sources'][-1]
    for name in ('gamma_low', 'gamma_high'):
        other = checks[name]['sources'][-1]
        within(np.subtract(other['offset_a'], nominal['offset_a']), 1e-6, 'scaled peak position')
        k = peaks[name].reference/REFERENCE
        within(other['w_s']/(k*nominal['w_s'])-1, 1e-9, 'scaled peak value')

    samples, zeros, decisions = [], [], []
    for name, peak in peaks.items():
        shape = 'nominal' if name.startswith('gamma_') else name
        p = reconstruct(peaks[shape], peak, prior[name]['rates_s'][1], prior[name]['sign'], PEAK_FLOOR)
        for f in FRACTIONS:
            rate = rates[name, f]
            a = reconstruct(areas[shape, f], areas[name, f], float(rate['area_rate_mm2_s']),
                            rate['sign_area_rate_mm2_s'], AREA_FLOOR)
            samples.append(dict(release=name, geometry=shape, fraction=f, gamma=peak.reference,
                                **{'peak_'+k: v for k, v in p.items()},
                                **{'area_'+k: v for k, v in a.items()}))
    write_csv(folder/'samples.csv', samples)

    for name, peak in peaks.items():
        if name.startswith('gamma_'):
            continue
        for target, budget in [('peak', peak), *((f, areas[name, f]) for f in FRACTIONS)]:
            z = budget.zero()
            zeros.append(dict(geometry=name, target=target, **asdict(budget), **asdict(z), error=z.error))
        for f in FRACTIONS:
            decision = comparison(peak, areas[name, f])
            decisions.append(dict(geometry=name, fraction=f, **decision))
            print(name, f, decision['separation'], decision['separation_error'], decision['intersection'])
    write_csv(folder/'zeros.csv', zeros)
    write_csv(folder/'comparison.csv', decisions)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
