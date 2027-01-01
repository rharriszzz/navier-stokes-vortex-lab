"""R437. Rebuild the shared and separate correction comparison and its certificates."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path

from . import ring_lag_readings_bounds as motion
from .ring_lag_arc import Onset
from .ring_lag_bias import M, P, R, U, ZERO
from .ring_lag_bias_audit import MODES, compare
from .ring_lag_bias_cases import scenarios
from .ring_lag_bias_inputs import recover
from .ring_lag_edges_check import span
from .ring_lag_mismatch_check import Catalog, axes, condition
from .ring_lag_readings import calibrate as independent
from .ring_lag_readings_audit import analyze as previous
from .ring_lag_readings_check import NEAR, _largest
from .ring_lag_report import Interval, contains
from .ring_lag_report_check import costs, masks_as_fields
from .ring_lag_steps_check import inputs_for
from .ring_lag_zero_check import bounds, record, sweep
from .ring_lag_zero_constraints import section, simplify
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv


def _rows(table, ref, regions, coordinate, label):
    for i, rows in enumerate(regions, 1):
        for n, (u, v, b, s) in enumerate(rows, 1):
            def coefficient(var):
                return (u, v).count(var)-(u, v).count(-var)
            table.append(dict(**ref, component=i, row=n, m=coefficient(M), p=coefficient(P),
                              **{label: coefficient(coordinate)}, bound=b, strict=int(s)))


def _limits(tables, name, check):
    """Preserve the joint (m,p,u) set as well as both (m,p,β) projections."""
    model = check.model
    ref = dict(scenario=name, mode=check.mode)
    _rows(tables['constraints'], ref, model.regions, R, 'beta')
    if not model.separate:
        regions = simplify((section(q, R, model.maximum) for q in model.joint), M)
        _rows(tables['joint'], dict(scenario=name), regions, U, 'u')
    pieces = motion.profile(model.limits, model.maximum)
    for j, (t, line, i, sign) in enumerate(pieces, 1):
        tables['profiles'].append(dict(**ref, piece=j, **span(t), base=line.base, rate=line.rate,
            attained=int(not line.strict), transition=i, sign=sign))
    return pieces


def _index(seq, b):
    return next((i for i, q in enumerate(seq, 1) if contains(q.span, b)), None)


def _comparison(tables, name, checks, curves, pools):
    """Overlay the exact affine profiles and decision intervals, including ties."""
    model = checks['shared'].model
    levels = {ZERO, model.maximum, model.maximum-model.epsilon}
    for mode, a in checks.items():
        for piece in (*a.stages, *curves[mode]):
            levels.update(piece.span[:2])
    for (s, line, *_), (t, other, *_) in product(*curves.values()):
        if line.rate != other.rate:
            b = (other.base-line.base)/(line.rate-other.rate)
            if contains(s, b) and contains(t, b):
                levels.add(b)
    cells = [Interval(v, v, True, True) for v in levels]
    cells.extend(Interval(x, y, False, False) for x, y in pairwise(sorted(levels)))
    for i, cell in enumerate(sorted(cells), 1):
        b = (cell.lo+cell.hi)/2
        indices = {}
        stages = []
        for mode, check in checks.items():
            j = _index(check.stages, b)
            stage = check.stages[j-1]
            stages.append(stage)
            indices[mode+'_interval'] = j
            indices[mode+'_profile'] = _index(curves[mode], b)
            for pool, value in costs(stage.union, pools).items():
                indices[mode+'_'+pool] = value
        a, d = (check.model.upper(b) for check in checks.values())
        if not a:
            effect = 'only separate' if d else 'neither'
        else:
            require(d and a[:2] <= d[:2], 'separate correction reduced the motion limit')
            effect = ('larger' if d.value > a.value else
                      'contact' if d.attained != a.attained else 'same')
        first, second = stages
        require(set(first.tiles) <= set(second.tiles), 'lost a tile')
        tables['comparison'].append(dict(scenario=name, cell=i, **span(cell),
            motion=effect, added_tiles=vector(sorted(set(second.tiles)-set(first.tiles))),
            same_union=int(first.union == second.union), **indices))
    return levels


def _path(model, witness, b):
    cost = model.requirements(s.z for s in witness.steps)
    require(cost.separate <= b and (model.separate or cost.shared == cost.separate),
            'reading spread or magnitude')
    return dict(minus=witness.m, plus=witness.p, u=witness.correction, largest=_largest(witness),
                spread=cost.spread, need_separate=cost.separate, need_shared=cost.shared)


def _step(model, witness, i):
    z, c, u = witness.steps[i].z, model.readings[i], witness.corrections[i]
    return dict(change=z-witness.steps[i-1].z if i else None, correction=u,
                residual=z-c-u if c is not None else None)


def _motion(tables, ref, model, b):
    lower, upper = model.lower(b), model.upper(b)
    require(bool(lower) == bool(upper), 'existence and upper limit disagree')
    tables['motion'].append(dict(**ref, beta=b, smallest=condition(lower),
        largest=upper.value if upper else None, attained=int(upper.attained) if upper else None,
        transition=upper.transition if upper else None, sign=upper.sign if upper else None))
    if not upper:
        return
    require(lower.radius <= upper.value <= model.maximum, 'motion bounds')
    d = lower.radius if lower.attained else min(lower.radius+NEAR/2, model.maximum)
    low, high = model.fit(b, d), model.extreme(b, tolerance=NEAR)
    require(_largest(low) == lower.radius if lower.attained else
            lower.radius < _largest(low) < lower.radius+NEAR, 'lower witness')
    require(_largest(high) == upper.value if upper.attained else
            upper.value-NEAR < _largest(high) < upper.value, 'upper witness')
    for label, w in (('smallest', low), ('largest', high)):
        tables['fits'].append(dict(**ref, end=label, **_path(model, w, b)))
        for i, (z, x, y, plus, minus) in enumerate(w.steps, 1):
            tables['extremes'].append(dict(**ref, end=label, pair=i, zero=z, x_plus=x,
                x_minus=y, r_plus=plus, r_minus=minus, **_step(model, w, i-1)))
    for i, parts in enumerate(model.changes(b), 1):
        for j, s in enumerate(parts, 1):
            tables['changes'].append(dict(**ref, transition=i, part=j, **span(s)))
    if not model.separate:
        for j, s in enumerate(model.offsets(b), 1):
            tables['corrections'].append(dict(**ref, tile=0, part=j, **span(s)))


def _pieces(tables, ref, check, b, here, geometries, shared):
    model = check.model
    for n, rows in enumerate(here.bands, 1):
        tables['bands'].append(dict(**ref, band=n, **bounds(rows)))
    cap = model.upper(b)
    for piece in here.pieces:
        key = dict(**ref, tile=piece.tile)
        first = len(tables['assignments'])
        record(tables, key, model.pairs, check.target.at(piece.m, piece.p), piece, geometries, shared)
        w = piece.witness
        for i, row in enumerate(tables['assignments'][first:]):
            row.update(_step(model, w, i))
        path = _path(model, w, b)
        largest = path['largest']
        require(largest < cap.value or largest == cap.value and cap.attained, 'exceeded change limit')
        tables['pieces'].append(dict(**key, **path, feasible=int(piece.masks is not None)))
        for i, parts in enumerate(check.support((piece.tile,), b), 1):
            require(any(contains(s, w.steps[i-1].z) for s in parts), 'witness outside support')
            for j, s in enumerate(parts, 1):
                tables['positions'].append(dict(**key, pair=i, part=j, **span(s)))
        if not model.separate:
            parts = model.offsets(b, check.tiles[piece.tile-1].box)
            require(any(contains(s, w.correction) for s in parts), 'lost common correction')
            for j, s in enumerate(parts, 1):
                tables['corrections'].append(dict(**key, part=j, **span(s)))


def _samples(tables, name, source, checks, levels, geometries, shared, prior):
    model = checks['shared'].model
    values = levels | {(a+b)/2 for a, b in pairwise(sorted(levels))}
    if source.startswith(('A-middle', 'B-middle', 'B-open-', 'B-shared', 'four-counts')):
        values.update(map(F, ('.005', '.01', '.015', '.02', '.03', '.04', '.05', '.06')))
    if source in ('B-shared-line', 'B-shared', 'four-counts', 'half-open', 'conflict'):
        values.add(F(1, 10**18))
    for i, b in enumerate(sorted(x for x in values if x <= model.maximum), 1):
        e = min(model.maximum, model.epsilon+b)
        for mode, check in checks.items():
            ref = dict(scenario=name, sample=i, mode=mode)
            m = check.model
            _motion(tables, ref, m, b)
            here = check.at(b)
            if not b or m.separate:
                now, old = m.upper(b), prior.model.upper(e)
                require((now and now[:2]) == (old and old[:2]) and m.lower(b) == prior.model.lower(e)
                        and m.sections(b) == prior.model.sections(e)
                        and m.changes(b) == prior.model.changes(e), 'R436 support and motion')
                require(here.stage.tiles == prior.stages[_index(prior.stages, e)-1].tiles,
                        'R436 reached tiles')
            tables['summary'].append(dict(**ref, beta=b, interval=1+check.stages.index(here.stage),
                state=here.state, bands=len(here.bands), pieces=len(here.pieces),
                feasible_pieces=sum(p.masks is not None for p in here.pieces),
                joint=here.joint.tile if here.joint else None, **masks_as_fields(here.union)))
            _pieces(tables, ref, check, b, here, geometries, shared)


def _shift(cut, e):
    if not cut:
        return None
    return Onset(ZERO, True) if cut.admits(e) else Onset(cut.radius-e, cut.attained)


def build(inputs, certificates, prior):
    tables = defaultdict(list)
    orders, geometries, _, _ = inputs
    catalog = Catalog(tables, orders, certificates)
    require(tables['scopes'] == prior['scopes'], 'R436 scopes')
    archived = {(r['scenario'], r['tile']): r['readings'] for r in prior['tiles']}
    shared = {}
    for name, source, h, k, r, c, e, t in scenarios():
        inputs_for(tables, name, tuple(q.step for q in h), t)
        tables['cases'][-1].update(kappa=k, rho=r, source=source, epsilon=e)
        for i, (obs, reading) in enumerate(zip(h, c, strict=True), -len(h)):
            tables['steps'][i].update(r_plus_lo=obs.plus[0], r_plus_hi=obs.plus[1],
                                      r_minus_lo=obs.minus[0], r_minus_hi=obs.minus[1],
                                      reading=reading)
        checks = compare(h, k, r, c, e, t)
        old = previous(independent(h, k, r, c), t)
        reverse = compare(h[::-1], k, r, c[::-1], e, t)
        require(checks['separate'].cuts == tuple(_shift(d, e) for d in old.cuts),
                'R436 shifted thresholds')
        curves = {}
        for mode, a in checks.items():
            require(a.stages == reverse[mode].stages, 'reversing the history changed decisions')
            curves[mode] = _limits(tables, name, a)
            sweep(tables, name, a, catalog, certificates)
        for i, (box, masks) in enumerate(old.tiles, 1):
            starts = {mode: condition(a.cuts[i-1]) for mode, a in checks.items()}
            require(archived[source, i] == condition(old.cuts[i-1]), 'R436 archived threshold')
            tables['tiles'].append(dict(scenario=name, tile=i, **axes(box), **starts,
                r436_error=archived[source, i], feasible=int(masks is not None),
                **masks_as_fields(masks), **costs(masks, catalog.pools)))
        levels = _comparison(tables, name, checks, curves, catalog.pools)
        _samples(tables, name, source, checks, levels, geometries, shared, old)
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 267
            and len({r['source'] for r in tables['cases']}) == 98, 'R437 scenario inventory')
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
