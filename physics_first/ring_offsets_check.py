"""Combine phase-periodic one-axis envelopes with the mixed bound and the direct map."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_map, ring_mixed_check as joint
from .ring_calibration import Interval, interval, rates
from .ring_contour_check import FINE
from .ring_far import ORIGINS, FarSection
from .ring_grid import GAPS, SHIFT, TAU, TrigRim, quadrature
from .ring_map_check import AXES, FLOW, SETTINGS, saved_interval
from .ring_mixed import FLOOR, H, ORDER, Patch, modes, rim_data
from .ring_offsets import (ANGLES, CHARGES, DIRECTIONS, PHASES, SPECTRAL, charges, exact_partition,
                           expand, response, split)
from .ring_phase import OFFSETS, PHASES as OBSERVED, info
from .ring_radius import require, within
from .ring_radius_check import EVIDENCE, read, save_json
from .ring_sensitivity import FacingSection
from .ring_sides import SIDES
from .ring_thresholds import write_csv

MID = {**{k: v[1] for k, v in AXES.items()}, 'order': 28, 'angles': ANGLES//2, 'phases': PHASES//2}
BINS = 128
PROBES = (*OFFSETS, .5/PHASES, 4179.5/PHASES, 18365.25/PHASES, 1.-.25/PHASES)


def add(*values):
    result = values[0]
    for x in values[1:]:
        result = result-study.NEGATIVE*x
    return result


def fixed(x):
    return Interval(x, x, x)


def maximum(*values):
    return Interval(*(max(getattr(value, k) for value in values) for k in ('value', 'low', 'high')))


def inputs():
    study.verify_manifest('r358', 29)
    upstream = joint.inputs()
    observed = {(r['release'], r['side'], float(r['phase_x']), float(r['phase_z'])):
                saved_interval(r, 'mixed') for r in read('r357/observations.csv')}
    limits = {r['release']: r for r in read('r357/comparison.csv')}
    require(len(observed) == 384 and tuple(limits) == GAPS, 'mixed inputs')
    for a, b in zip(modes(), read('r357/modes.csv'), strict=True):
        require(all(v == float(b[k]) for k, v in a.items()), 'mode bounds')
    for label, row in limits.items():
        for k in ('factor', 'effect'):
            require(saved_interval(row, k) == saved_interval(upstream[3][label], k), k)
    return (*upstream, observed, limits)


def controls():
    center = np.array([.061, -.017])
    quartic = Patch.sample(center, 10, lambda xz: xz**4)
    low = Patch.sample(center, 10, lambda xz: xz**3+xz[:, ::-1]**2+SHIFT)
    result = []
    for sign in (1, -1):
        curve = TrigRim(center, sign, np.full(64, 1.1))
        for axis in (0, 1):
            clean = response(expand(low, curve, axis), angles=8192, phases=1024)
            zero = within(clean, 1e-11, 'reproduced subspace')
            spectrum = expand(quartic, curve, axis)
            values = response(spectrum)
            bound = charges(quartic, curve, spectrum)
            err = 0.
            for phase in PROBES:
                theta, w = quadrature(exact_partition(curve, axis, phase), 12)
                xz, normal = rim_data(curve, theta)
                t = (xz[:, axis]/H-phase) % 1.
                exact = -H**4*w @ (normal[:, axis]*(t+1)*t*(1-t)*(2-t))
                via_grid = split(quartic, curve, axis, phase, 12)
                within(exact-via_grid, 1e-11, 'manufactured split')
                at = round(phase*PHASES) % PHASES
                floor = bound['total']
                if phase in OFFSETS:
                    floor -= bound['between']
                err = max(err, within(values[at]-exact, floor, 'manufactured response'))
            require(np.ptp(values) > .0001, 'trivial control')
            result.append(dict(normal_y=sign, axis=DIRECTIONS[axis], zero=zero, discrepancy=err,
                               minimum=values.min(), maximum=values.max(), **bound))
    return dict(polynomial=result, direct_linear=ring_map.controls())


@dataclass(frozen=True)
class AxisResult:
    knots: np.ndarray
    error: float
    envelope: dict

    def at(self, phase):
        idx = round(phase*PHASES)
        require(idx/PHASES == phase, 'off knot')
        point_charge = sum(self.envelope[k] for k in CHARGES if k != 'between')
        return Interval.around(self.knots[idx % PHASES], self.error+point_charge)


def probes(curve, patch, axis, values, allowance, meta, tables):
    change = independent = drift = 0.
    for phase in PROBES:
        primary = split(patch, curve, axis, phase, 12)
        earlier = split(patch, curve, axis, phase, 8)
        shifted = split(patch, curve, axis, phase+1., 12, SHIFT)
        step = within(primary-earlier, FLOOR, 'split quadrature')
        moved = within(primary-shifted, 1e-8, 'period and drift')
        node = round(phase*PHASES) % PHASES
        delta = abs(primary-values[node])
        limit = allowance['total']
        if phase in OFFSETS:
            limit -= allowance['between']
            independent = max(independent, within(delta, FLOOR, 'independent integral'))
        require(delta < limit, 'split outside analytic allowance')
        change, drift = max(change, step), max(drift, moved)
        tables['probes'].append(dict(**meta, phase=phase, node=node, fine=primary, earlier=earlier,
                                     shifted=shifted, at_node=values[node], error=delta, limit=limit))
    return dict(split=independent, gauss=change, drift=drift)


def one_axis(fields, curves, axis, meta, tables):
    by_origin = {}
    parts = []
    envelopes = {}
    for origin in ORIGINS:
        detail = dict(**meta, origin=origin)
        rim = curves[origin, 'fine']
        patch = fields[FINE.source, ORDER]
        reference = expand(patch, rim, axis)
        fine = response(reference)
        by_origin[origin] = fine
        envelope = envelopes[origin] = charges(patch, rim, reference)
        tables['charges'].append(dict(**detail, **envelope))
        tests = probes(rim, patch, axis, fine, envelope, detail, tables)

        def record(name, spectrum, angles=ANGLES, phases=PHASES, independent=False):
            values = (fine if name == 'fine' else response(spectrum, angles, phases, independent))
            step = PHASES//phases
            diff = float(abs(fine[::step]-values).max())
            tables['budgets'].append(dict(**detail, setting=name, angles=angles, phases=phases,
                                          degree=spectrum.degree, discarded=spectrum.discarded,
                                          minimum=values.min(), maximum=values.max(), change=diff,
                                          digest=sha256(values.astype('<f8').tobytes()).hexdigest()))
            return diff

        record('fine', reference)
        differences = {}
        for name, setting in SETTINGS.items():
            if name != 'fine':
                candidate = expand(fields[setting.source, ORDER], curves[origin, name], axis)
                differences[name] = record(name, candidate)
        for n in (24, 28):
            candidate = expand(fields[FINE.source, n], rim, axis)
            differences[f'order_{n}'] = record(f'order_{n}', candidate)
        for n in (ANGLES//4, ANGLES//2):
            differences[f'angles_{n}'] = record(f'angles_{n}', reference, angles=n)
        for n in (PHASES//4, PHASES//2):
            differences[f'phases_{n}'] = record(f'phases_{n}', reference, phases=n)
        other = expand(patch, rim, axis, True, 2*SPECTRAL)
        alt = within(record('independent', other, independent=True), FLOOR, 'independent series')
        last = {k: within(differences[f'{k}_{mid}'], FLOOR, 'last '+k) for k, mid in MID.items()}
        items = dict(floor=FLOOR, independent=alt, **tests, **last)
        parts.append(dict(**detail, **items, subtotal=sum(items.values())))
    peak, line = (by_origin[name] for name in ORIGINS)
    shift = within(peak-line, FLOOR, 'origin')
    error = max(x['subtotal'] for x in parts)+shift
    for part in parts:
        tables['uncertainty'].append(dict(**part, shift=shift, total=error))
    return AxisResult(peak, error, envelopes['peak'])


def contrast(label, axis, a, b, factor, effect, tables):
    """Only differences at the same translation are eligible."""
    values = a.knots-b.knots
    meta = dict(release=label, axis=DIRECTIONS[axis])
    error = a.error+b.error
    charges = {k: a.envelope[k]+b.envelope[k] for k in CHARGES}
    charge = a.envelope['total']+b.envelope['total']
    for i, group in enumerate(np.split(values, BINS)):
        start = i*len(group)
        tables['sectors'].append(dict(**meta, start=start/PHASES, count=len(group),
                                      facing=a.knots[start], far=b.knots[start], first=group[0],
                                      minimum=group.min(), maximum=group.max(),
                                      argmin=int(start+group.argmin()), argmax=int(start+group.argmax())))
    # E is negative. The most positive flux change gives the lowest signed percentage.
    lo = Interval.around(float(values.min()), error)
    hi = Interval.around(float(values.max()), error)
    scale = study.PERCENT*factor/effect
    require(scale.sign == 'negative', 'sign of effect')
    low_pct, high_pct = scale*hi, scale*lo
    padding = abs(scale)*fixed(charge)
    row = dict(**meta, uncertainty=error, **charges, charge=charge,
               **study.columns(minimum=lo, maximum=hi, low_pct=low_pct,
                               high_pct=high_pct, allowance=padding))
    tables['ranges'].append(row)
    return low_pct, high_pct, padding


def enclose(ideal, x, z, mixed):
    base = saved_interval(ideal, 'pct')
    low = add(base, x[0], z[0])
    high = add(base, x[1], z[1])
    allowance = add(x[2], z[2], mixed)
    lower, upper = low-allowance, add(high, allowance)
    worst = maximum(abs(lower), abs(upper))
    margin = study.ONE-worst
    decision = 'sufficient' if margin.sign == 'positive' else 'inconclusive'
    return dict(decision=decision, **study.columns(base=base, low_knots=low, high_knots=high,
                mixed=mixed, x_allowance=x[2], z_allowance=z[2], allowance=allowance,
                lower=lower, upper=upper, worst=worst, margin=margin))


def reconstruct(label, sides, exact, old, old_rims, observations, factor, summary, tables):
    for phase in OBSERVED:
        meta = info(label, phase)
        nets = {}
        for side in SIDES:
            base = saved_interval(exact, side)
            a, b = (sides[side, d].at(phase[d]) for d in (0, 1))
            joint_error = observations[label, side, *phase]
            rebuilt = nets[side] = add(base, a, b, joint_error)
            direct = saved_interval(old_rims[label, side, *phase], 'net')
            difference = rebuilt-direct
            within(difference.value, 5*FLOOR, 'reconstruction')
            require(difference.low <= 0 <= difference.high, 'reconstruction sensitivity')
            tables['rims'].append(dict(**meta, side=side, **study.columns(
                base=base, x=a, z=b, joint=joint_error, rebuilt=rebuilt, direct=direct,
                discrepancy=difference)))
        ref = old[label, *phase]
        measured = factor*(nets['facing']-nets['far'])
        prior = saved_interval(ref, 'estimate')
        diff = measured-prior
        within(diff.value, 10*FLOOR*factor.high, 'corrected estimate')
        require(diff.low <= 0 <= diff.high, 'corrected sensitivity')
        pct = saved_interval(ref, 'pct')
        require(summary['low_lower'] <= pct.low and pct.high <= summary['high_upper'],
                'prior measurement outside envelope')
        tables['checks'].append(dict(**meta, original_decision=ref['decision'],
                                     **study.columns(estimate=measured, direct=prior,
                                                     discrepancy=diff, original_pct=pct)))


def run(folder):
    cases, levels, factor, exact, front, old, old_rims, observed, limits = inputs()
    back = rates(EVIDENCE/'r352', 'far.csv')
    folder.mkdir()
    tests = dict(**controls(), patches=[], direct=[], geometry=[])
    save_json(folder/'controls.json', tests)
    tables = {k: [] for k in ('charges', 'probes', 'budgets', 'uncertainty', 'sectors',
                              'ranges', 'comparison', 'rims', 'checks')}
    for label in GAPS:
        case = cases[label]
        counts = (*AXES['source'], FINE.source)
        labs = {n: FacingSection(case, True, n) for n in counts}
        far = {n: FarSection(case, True, n) for n in counts}
        tests['geometry'].append(dict(release=label, facing=case.bounds(), far=far[FINE.source].bounds))
        sides = {}
        for side, sign, sections, archive in zip(SIDES, (1, -1), (labs, far), (front, back), strict=True):
            ref = interval(archive[label, .5, 'pair'], FLOW)
            curves, _, net = study.geometry(labs, sections, label, side, sign, levels, ref,
                                             tests['direct'])
            require(saved_interval(exact[label], side) == net, 'changed direct measurement')
            fields, checks = joint.patches(curves['line', 'fine'].center, labs, curves['peak', 'fine'])
            tests['patches'].append(dict(release=label, side=side, **checks))
            save_json(folder/'controls.json', tests)
            for axis, k in enumerate(DIRECTIONS):
                meta = dict(release=label, side=side, axis=k)
                sides[side, axis] = one_axis(fields, curves, axis, meta, tables)
                print(label, side, k, sides[side, axis].error, sides[side, axis].envelope['total'],
                      flush=True)
        effect = saved_interval(exact[label], 'effect')
        contributions = [contrast(label, d, sides['facing', d], sides['far', d], factor, effect, tables)
                         for d in (0, 1)]
        mixed = saved_interval(limits[label], 'mixed_pct')
        result = enclose(exact[label], *contributions, mixed)
        tables['comparison'].append(dict(release=label, **result))
        print(label, result['decision'], result['low_lower'], result['high_upper'],
              result['low_margin'], flush=True)
        reconstruct(label, sides, exact[label], old, old_rims, observed, factor, result, tables)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
    require(tuple(map(len, tables.values())) == (24, 288, 384, 24, 768, 6, 3, 384, 192),
            'offset inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
