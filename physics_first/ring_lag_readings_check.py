"""R436. Build the decision tables and certificates from the frozen comparison."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

from . import ring_lag_readings_bounds as motion
from .ring_lag_edges_check import span
from .ring_lag_mismatch_check import Catalog, axes, condition
from .ring_lag_readings import M, P, R, ZERO
from .ring_lag_readings_audit import compare
from .ring_lag_readings_cases import scenarios
from .ring_lag_readings_inputs import recover
from .ring_lag_report import contains
from .ring_lag_report_check import costs, masks_as_fields
from .ring_lag_sequence_audit import analyze as ordered
from .ring_lag_steps_check import inputs_for
from .ring_lag_zero_check import bounds, record, sweep
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv

NEAR = F(1, 10**6)


def _largest(witness):
    return max((abs(y.z-x.z) for x, y in pairwise(witness.steps)), default=ZERO)


def _limits(tables, name, model):
    """Archive complete band inequalities and the sharp and simple upper limits."""
    for i, rows in enumerate(model.regions, 1):
        for n, (u, v, b, s) in enumerate(rows, 1):
            def coefficient(var):
                return (u, v).count(var)-(u, v).count(-var)
            tables['constraints'].append(dict(scenario=name, component=i, row=n,
                m=coefficient(M), p=coefficient(P), error=coefficient(R), bound=b, strict=int(s)))
    levels = {ZERO, model.maximum}
    for key, limits in (('sharp', model.limits), ('intervals', model.independent)):
        for j, (t, line, i, sign) in enumerate(motion.profile(limits, model.maximum), 1):
            levels.update(t[:2])
            tables['profiles'].append(dict(scenario=name, bound=key, piece=j, **span(t),
                base=line.base, rate=line.rate, attained=int(not line.strict), transition=i, sign=sign))
    return levels


def _record_fit(tables, ref, key, witness):
    tables['fits'].append(dict(**ref, end=key, minus=witness.m, plus=witness.p,
                               largest=_largest(witness)))
    for i, (z, x, y, a, b) in enumerate(witness.steps, 1):
        tables['extremes'].append(dict(**ref, end=key, pair=i, zero=z, x_plus=x, x_minus=y,
                                       r_plus=a, r_minus=b))


def _motion(tables, ref, model, e):
    lower = model.lower(e)
    upper = model.upper(e)
    raw = motion.peak(model.independent, e)
    require(bool(lower) == bool(upper), 'existence and upper limit disagree')
    tables['motion'].append(dict(**ref, error=e, smallest=condition(lower),
        largest=upper.value if upper else None, attained=int(upper.attained) if upper else None,
        transition=upper.transition if upper else None, sign=upper.sign if upper else None,
        independent=raw.value))
    if not upper:
        return
    require(lower.radius <= upper.value <= raw.value and raw.attained, 'motion bounds')
    d = lower.radius if lower.attained else min(lower.radius+NEAR/2, model.maximum)
    low, high = model.fit(e, d), model.extreme(e, tolerance=NEAR)
    require(_largest(low) == lower.radius if lower.attained else
            lower.radius < _largest(low) < lower.radius+NEAR, 'lower witness')
    require(_largest(high) == upper.value if upper.attained else
            upper.value-NEAR < _largest(high) < upper.value, 'upper witness')
    _record_fit(tables, ref, 'smallest', low)
    _record_fit(tables, ref, 'largest', high)
    for i, parts in enumerate(model.changes(e), 1):
        for j, s in enumerate(parts, 1):
            tables['changes'].append(dict(**ref, transition=i, part=j, **span(s)))


def _pieces(tables, ref, check, e, here, geometries, shared):
    model = check.model
    for n, rows in enumerate(here.bands, 1):
        tables['bands'].append(dict(**ref, band=n, **bounds(rows)))
    cap = check.cap(e)
    for piece in here.pieces:
        key = dict(**ref, tile=piece.tile)
        first = len(tables['assignments'])
        record(tables, key, model.pairs, check.target.at(piece.m, piece.p), piece, geometries, shared)
        steps = piece.witness.steps
        missed = []
        for j, (row, act, c) in enumerate(zip(tables['assignments'][first:], steps, model.readings,
                                               strict=True), 1):
            row['change'] = act.z-steps[j-2].z if j > 1 else None
            row['reading_error'] = abs(act.z-c) if c is not None else None
            if c is not None and abs(act.z-c) > e:
                missed.append(j)
        largest = _largest(piece.witness)
        require(largest < cap.value or largest == cap.value and cap.attained, 'exceeded change limit')
        if check.mode == 'readings':
            require(not missed, 'lost a reading')
            for i, parts in enumerate(check.support((piece.tile,), e), 1):
                require(any(contains(s, steps[i-1].z) for s in parts), 'witness outside support')
                for j, s in enumerate(parts, 1):
                    tables['positions'].append(dict(**key, pair=i, part=j, **span(s)))
        tables['pieces'].append(dict(**key, minus=piece.m, plus=piece.p, largest=largest,
            missed=vector(missed), feasible=int(piece.masks is not None)))


def _samples(tables, name, checks, levels, geometries, shared):
    model = checks['readings'].model
    cuts = levels | {s.span.lo for a in checks.values() for s in a.stages}
    values = cuts | {(a+b)/2 for a, b in pairwise(sorted(cuts))}
    if name.startswith(('A-middle', 'B-middle', 'B-open-', 'B-shared', 'four-counts')):
        values.update(map(F, ('.005', '.01', '.015', '.02', '.03', '.04', '.06')))
    if name in ('B-shared-line', 'B-shared', 'four-counts', 'half-open', 'conflict'):
        values.add(F(1, 10**18))
    for i, e in enumerate(sorted(x for x in values if x <= model.maximum), 1):
        base = dict(scenario=name, sample=i)
        _motion(tables, base, model, e)
        for mode, check in checks.items():
            ref = dict(**base, mode=mode)
            here = check.at(e)
            tables['summary'].append(dict(**ref, error=e, interval=1+check.stages.index(here.stage),
                state=here.state, bands=len(here.bands), pieces=len(here.pieces),
                feasible_pieces=sum(p.masks is not None for p in here.pieces),
                joint=here.joint.tile if here.joint else None, **masks_as_fields(here.union)))
            _pieces(tables, ref, check, e, here, geometries, shared)


def _endpoints(tables, name, checks, prior):
    """No readings and ε = 2ρ both recover R435 without a transition restriction."""
    model, target = checks['readings'].model, checks['readings'].target
    old = ordered(checks['sharp'].sequence, target)
    end = old.at(model.maximum)
    if name in prior:
        require(prior[name] == vector(end.stage.tiles), 'R435 archived endpoint')
    unread = compare(model.pairs, model.kappa, model.rho, target=target)
    for group in (checks, unread):
        for a in group.values():
            # Even the sharp cap is then redundant with the original history.
            require(a.stages[-1].tiles == end.stage.tiles, 'unrestricted tiles changed')
            if group is unread:
                require(len(a.stages) == 1, 'missing readings constrained the zeros')
    tables['endpoints'].append(dict(scenario=name, error=model.maximum, archived=int(name in prior),
        state=end.state, tiles=vector(end.stage.tiles), **masks_as_fields(end.union)))
    return old


def build(inputs, certificates, prior):
    tables = defaultdict(list)
    orders, geometries, _, _ = inputs
    catalog = Catalog(tables, orders, certificates)
    require(tables['scopes'] == prior['scopes'], 'R435 scopes')
    last = {r['scenario']: r['tiles'] for r in prior['ranges'] if r['mode'] == 'ordered'}
    shared = {}
    for name, h, k, r, c, t in scenarios():
        inputs_for(tables, name, tuple(q.step for q in h), t)
        tables['cases'][-1].update(kappa=k, rho=r)
        for i, (obs, reading) in enumerate(zip(h, c, strict=True), -len(h)):
            tables['steps'][i].update(r_plus_lo=obs.plus[0], r_plus_hi=obs.plus[1],
                                      r_minus_lo=obs.minus[0], r_minus_hi=obs.minus[1],
                                      reading=reading)
        checks = compare(h, k, r, c, t)
        old = _endpoints(tables, name, checks, last)
        reverse = compare(h[::-1], k, r, c[::-1], t)
        direct = checks['readings']
        levels = _limits(tables, name, direct.model)
        for mode, a in checks.items():
            require(a.stages == reverse[mode].stages, 'reversing a history changed the decisions')
            sweep(tables, name, a, catalog, certificates)
        for i, (box, masks) in enumerate(direct.tiles, 1):
            starts = {mode: condition(a.cuts[i-1]) for mode, a in checks.items()}
            tables['tiles'].append(dict(scenario=name, tile=i, **axes(box), **starts,
                r435_change=condition(old.cuts[i-1]), feasible=int(masks is not None),
                **masks_as_fields(masks), **costs(masks, catalog.pools)))
        _samples(tables, name, checks, levels, geometries, shared)
    require(len(last) == sum(t['archived'] for t in tables['endpoints']) == 72, 'R435 cases')
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 98,
            'R436 scenario inventory')
    return tables


def run(folder: Path):
    tables = build(*recover())
    folder.mkdir()
    for name, records in tables.items():
        write_csv(folder/(name+'.csv'), records)
        print(name, len(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    run(parser.parse_args().folder)
