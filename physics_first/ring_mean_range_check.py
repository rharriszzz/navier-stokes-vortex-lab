"""Enclose all translations and square widths using the same width index on both axes."""
import argparse
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np

from . import ring_grid_check as study, ring_mean_bound_check as joint
from .ring_average import WINDOWS, SquareSource, release_patches
from .ring_calibration import Interval
from .ring_contour_check import FINE
from .ring_far import ORIGINS
from .ring_grid import GAPS, PLACEMENTS, SHIFT, TAU, TrigRim, quadrature
from .ring_map_check import SETTINGS, saved_interval
from .ring_mean_bound import split
from .ring_mean_modes import catalogue
from .ring_mean_range import CHARGES, COUNT, charges, responses, spectra, value
from .ring_mixed import FLOOR, H, ORDER, rim_data
from .ring_mixed_check import cuts
from .ring_offsets import ANGLES, DIRECTIONS, PHASES, exact_partition
from .ring_offsets_check import MID, add, fixed, maximum
from .ring_phase import AxisCuts
from .ring_radius import require, within
from .ring_radius_check import read, save_json
from .ring_sides import SIDES
from .ring_thresholds import write_csv
from .ring_transfer import outlines
from .ring_transfer_check import agreement

BINS = 64
PROBES = ((.125, .625, .375), (.875, .25, .9), (0., 0., 0.), (.5, .5, 1.),
          (.5/PHASES, 1.-.25/PHASES, .61), (7319.75/PHASES, 8412.5/PHASES, .03),
          (.431, .931, .807), (.323, .067, .999))


def inputs():
    study.verify_manifest('r364', 49)
    upstream = joint.inputs()
    modes, exact, _ = catalogue()
    for a, b in zip(modes, read('r363/modes.csv'), strict=True):
        require(all(v == float(b[k]) for k, v in a.items()), 'mode envelopes')
    for a, b in zip(exact, read('r363/coefficients.csv'), strict=True):
        require(all(str(v) == b[k] for k, v in a.items()), 'exact control net')
    old = {(*joint.survey.index(r), r['side']): r for r in read('r363/observations.csv')}
    constants = {(r['release'], r['side']): saved_interval(r, 'constant')
                 for r in read('r363/rims.csv')}
    mixed = {r['release']: r for r in read('r363/comparison.csv')}
    require(len(old) == 96 and len(constants) == 6 and tuple(mixed) == GAPS, 'prior allowances')
    return (*upstream, old, constants, mixed)


def manufactured():
    center = np.array([.061, -.017])
    p = SquareSource.sample(center, 10, lambda xz: xz**4)
    q = SquareSource.sample(center, 10, lambda xz: xz**3+xz[:, ::-1]+SHIFT)
    records = []
    for sign in (1, -1):
        rim = TrigRim(center, sign, np.full(64, 1.1))
        low = spectra(q, rim)
        high = spectra(p, rim)
        for d in (0, 1):
            zero = within(responses(low[d], angles=8192, phases=1024), 1e-11, 'reproduction')
            data = responses(high[d])
            limits = charges(rim, high[d])
            error = 0.
            for x, z, ratio in PROBES:
                phase = (x, z)[d]
                theta, w = quadrature(exact_partition(rim, d, phase), 12)
                xz, normal = rim_data(rim, theta)
                t = (xz[:, d]/H-phase) % 1.
                expected = H**4*w @ (normal[:, d]*joint.quartic(t, ratio))
                delta = value(data, phase, ratio)-expected
                limit = point_limit(limits, phase)
                error = max(error, within(delta, limit, 'quartic integral'))
            require(np.ptp(data) > .0001, 'trivial control')
            records.append(dict(normal_y=sign, axis=DIRECTIONS[d], zero=zero, discrepancy=error,
                                **limits))
    return records


def point_limit(bounds, phase):
    at_knot = (phase*PHASES).is_integer()
    return bounds['total']-(bounds['between'] if at_knot else 0.)


def tests_at_phases(source, curve, fine, bounds, meta, tables):
    cache = AxisCuts()
    moved = source.coefficients.copy()
    moved[:, 0, 0] += SHIFT
    translated = replace(source, coefficients=moved)
    worst = np.zeros((2, 3))
    for x, z, ratio in PROBES:
        phase = (x, z)
        knots = cuts(curve, phase, cache)
        def signed(patch, p, order):
            return split(patch, curve, knots, p, ratio, order, True)[1:3]
        primary = signed(source, phase, 12)
        last = abs(primary-signed(source, phase, 8))
        drift = abs(primary-signed(translated, (x+1., z+1.), 12))
        for d, t in enumerate(phase):
            estimate = value(fine[d], t, ratio)
            diff = abs(primary[d]-estimate)
            limit = point_limit(bounds[d], t)
            within(diff, limit, 'analytic probe allowance')
            within([diff, last[d], drift[d]], FLOOR, 'independent probe')
            within(drift[d], 1e-8, 'period and drift')
            worst[d] = np.maximum(worst[d], [diff, last[d], drift[d]])
            tables['probes'].append(dict(**meta, axis=DIRECTIONS[d], phase_x=x, phase_z=z,
                                          ratio=ratio, phase=t, node=round(t*PHASES) % PHASES,
                                          direct=primary[d], estimate=estimate, difference=diff,
                                          limit=limit, gauss=last[d], drift=drift[d]))
    return [dict(split=d[0], gauss=d[1], drift=d[2]) for d in worst]


@dataclass(frozen=True)
class Response:
    values: np.ndarray
    bounds: dict
    error: float

    def at(self, phase, ratio):
        require((phase*PHASES).is_integer(), 'off knot')
        return Interval.around(value(self.values, phase, ratio),
                               self.error+point_limit(self.bounds, phase))


def two_axes(o, sources, tables):
    series, charges_by_origin = {}, {}
    parts = [[], []]
    source = sources[FINE.source, ORDER]
    for origin in ORIGINS:
        curve = o.curves[origin, 'fine']
        meta = dict(**o.meta(), origin=origin)
        primary = spectra(source, curve)
        fine = series[origin] = [responses(v) for v in primary]
        allowance = charges_by_origin[origin] = [charges(curve, v) for v in primary]
        checks = tests_at_phases(source, curve, fine, allowance, meta, tables)
        changes = {}

        def setting(name, group, angles=ANGLES, phases=PHASES, alternate=False):
            steps = []
            for d, spectrum in enumerate(group):
                data = fine[d] if name == 'fine' else responses(spectrum, angles, phases, alternate)
                step = PHASES//phases
                diff = abs(fine[d][:, ::step]-data)
                steps.append(float(diff.max()))
                tables['budgets'].append(dict(**meta, axis=DIRECTIONS[d], setting=name, angles=angles,
                    phases=phases, degree=spectrum.degree, discarded=spectrum.discarded,
                    minimum=data.min(), maximum=data.max(), change=steps[-1],
                    digest=sha256(data.astype('<f8').tobytes()).hexdigest()))
            changes[name] = steps

        setting('fine', primary)
        for name, orders in SETTINGS.items():
            if name != 'fine':
                setting(name, spectra(sources[orders.source, ORDER], o.curves[origin, name]))
        for n in (24, 28):
            setting(f'order_{n}', spectra(sources[FINE.source, n], curve))
        for n in (ANGLES//4, ANGLES//2):
            setting(f'angles_{n}', primary, angles=n)
        for n in (PHASES//4, PHASES//2):
            setting(f'phases_{n}', primary, phases=n)
        setting('independent', spectra(source, curve, True), alternate=True)
        for d, axis in enumerate(DIRECTIONS):
            tables['charges'].append(dict(**meta, axis=axis, **allowance[d]))
            alt = within(changes['independent'][d], FLOOR, 'independent series')
            last = {k: within(changes[f'{k}_{mid}'][d], FLOOR, k) for k, mid in MID.items()}
            items = dict(floor=FLOOR, independent=alt, **checks[d], **last)
            parts[d].append(dict(**meta, axis=axis, **items, subtotal=sum(items.values())))
    result = []
    for d in (0, 1):
        shift = within(series['peak'][d]-series['line'][d], FLOOR, 'origin')
        error = max(v['subtotal'] for v in parts[d])+shift
        tables['uncertainty'].extend(dict(**v, shift=shift, total=error) for v in parts[d])
        result.append(Response(series['peak'][d], charges_by_origin['peak'][d], error))
    return result


def contrast(label, d, responses_by_side, scale, tables):
    require(scale.sign == 'negative', 'percentage scale')
    a, b = [responses_by_side[side][d] for side in SIDES]
    error = a.error+b.error
    charge = a.bounds['total']+b.bounds['total']
    details = {k: a.bounds[k]+b.bounds[k] for k in CHARGES}
    extra = abs(scale)*fixed(charge)
    result = []
    for q, values in enumerate(a.values-b.values):
        meta = dict(release=label, axis=DIRECTIONS[d], width_index=q)
        for i, segment in enumerate(np.split(values, BINS)):
            start = i*len(segment)
            tables['sectors'].append(dict(**meta, start=start/PHASES, count=len(segment),
                first=segment[0], minimum=segment.min(), maximum=segment.max(),
                argmin=int(start+segment.argmin()), argmax=int(start+segment.argmax())))
        low = Interval.around(values.min(), error)
        high = Interval.around(values.max(), error)
        left, right = scale*high, scale*low
        tables['ranges'].append(dict(**meta, uncertainty=error, **details, charge=charge,
            **study.columns(minimum=low, maximum=high, low_pct=left, high_pct=right, allowance=extra)))
        result.append((left, right, extra))
    return result


def minimum(values):
    return Interval(*(min(getattr(v, key) for v in values) for key in ('value', 'low', 'high')))


def enclose(label, ideal, prior, contributions, tables):
    base = saved_interval(ideal, 'pct')
    c, mixed = (saved_interval(prior, k) for k in ('constant', 'mixed'))
    lows, highs = [], []
    for q, (x, z) in enumerate(zip(*contributions, strict=True)):
        left, right = [add(base, c, x[k], z[k]) for k in (0, 1)]
        extra = add(x[2], z[2], mixed)
        lower, upper = left-extra, add(right, extra)
        lows.append(lower)
        highs.append(upper)
        tables['widths'].append(dict(release=label, width_index=q, **study.columns(
            low_knots=left, high_knots=right, allowance=extra, lower=lower, upper=upper)))
    require(len(lows) == COUNT, 'width inventory')
    lower, upper = minimum(lows), maximum(*highs)
    worst = maximum(abs(lower), abs(upper))
    margin = study.ONE-worst
    decision = 'sufficient' if margin.sign == 'positive' else 'inconclusive'
    row = dict(release=label, decision=decision, **study.columns(base=base, constant=c, mixed=mixed,
        lower=lower, upper=upper, worst=worst, margin=margin))
    tables['comparison'].append(row)
    return row


def verify(label, sides, constants, old, exact, prior, rims, factor, summary, tables):
    for w, phase in product(WINDOWS, PLACEMENTS):
        meta = dict(release=label, width_mm=w, **study.properties((H, *phase)))
        nets = []
        for side in SIDES:
            k = (label, w, *phase, side)
            pieces = [saved_interval(exact, side), constants[label, side]]
            delta = {}
            for d, axis in enumerate(DIRECTIONS):
                response = sides[side][d].at(phase[d], w/H)
                before = saved_interval(old[k], axis)
                delta['difference_'+axis] = agreement(response, before, FLOOR, 'R363 '+axis)
                pieces.append(response)
            pieces.append(saved_interval(old[k], 'mixed'))
            total = add(*pieces)
            direct = saved_interval(rims[k], 'net')
            diff = agreement(total, direct, 6*FLOOR, 'R362 net')
            nets.append(total)
            terms = dict(zip(('base', 'constant', 'x', 'z', 'mixed'), pieces, strict=True))
            tables['rims'].append(dict(**meta, side=side,
                **study.columns(**terms, **delta, rebuilt=total, direct=direct, discrepancy=diff)))
        rebuilt = factor*(nets[0]-nets[1])
        row = prior[label, w, *phase]
        direct = saved_interval(row, 'estimate')
        delta = agreement(rebuilt, direct, 12*FLOOR*factor.high, 'R362 corrected estimate')
        pct = saved_interval(row, 'pct')
        require(summary['low_lower'] <= pct.low and pct.high <= summary['high_upper'],
                'R362 interval outside envelope')
        tables['checks'].append(dict(**meta, **study.columns(rebuilt=rebuilt, direct=direct,
                                                            discrepancy=delta, observed_pct=pct)))


def run(folder: Path):
    refs, previous, rims, observations, constants, limits = inputs()
    folder.mkdir()
    tests = dict(**joint.manufactured(), response=manufactured(), geometry=[], direct=[], patches=[])
    save_json(folder/'controls.json', tests)
    tables = {k: [] for k in ('charges', 'budgets', 'uncertainty', 'probes', 'sectors', 'ranges',
                              'widths', 'comparison', 'rims', 'checks')}
    for label in GAPS:
        sides = {}
        for o in outlines(refs, label, tests):
            sources = release_patches(o, FINE.source)
            tests['patches'].append(joint.probes(o, sources))
            save_json(folder/'controls.json', tests)
            sides[o.side] = two_axes(o, sources, tables)
            print(label, o.side, [r.error for r in sides[o.side]], flush=True)
        effect = saved_interval(refs.exact[label], 'effect')
        scale = study.PERCENT*refs.factor/effect
        changes = [contrast(label, d, sides, scale, tables) for d in (0, 1)]
        summary = enclose(label, refs.exact[label], limits[label], changes, tables)
        print(label, summary['decision'], summary['low_lower'], summary['high_upper'],
              summary['low_margin'], flush=True)
        verify(label, sides, constants, observations, refs.exact[label], previous, rims,
               refs.factor, summary, tables)
        for name, rows in tables.items():
            write_csv(folder/(name+'.csv'), rows)
    require(tuple(map(len, tables.values())) == (24, 384, 24, 192, 6528, 102, 51, 3, 96, 48),
            'range inventory')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
