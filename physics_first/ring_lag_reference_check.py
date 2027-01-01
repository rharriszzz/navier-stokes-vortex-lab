"""R438. Reconstruct both reference choices and save the comparison certificates."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path

from . import ring_lag_readings_bounds as motion
from .ring_flight_check import rows
from .ring_lag_bias import M, R, U, ZERO, calibrate as original
from .ring_lag_bias_audit import analyze as before
from .ring_lag_bias_check import _index, _rows
from .ring_lag_edges_check import span
from .ring_lag_mismatch_check import Catalog, axes, condition
from .ring_lag_readings_check import NEAR, _largest
from .ring_lag_reference import compare
from .ring_lag_reference_cases import CONTROLS, scenarios
from .ring_lag_reference_inputs import fields, recover
from .ring_lag_reference_paths import exclusive, first
from .ring_lag_report import Interval, contains
from .ring_lag_report_check import costs, masks_as_fields
from .ring_lag_sequence import SQUARE
from .ring_lag_steps_check import inputs_for
from .ring_lag_zero_check import bounds, record, sweep
from .ring_lag_zero_constraints import section, simplify
from .ring_movements_check import vector
from .ring_radius import require
from .ring_thresholds import write_csv


def _limits(tables, name, check):
    """Exact joint band and u, band and β, signed u differences and motion curve."""
    model = check.model
    ref = dict(scenario=name, mode=check.mode)
    _rows(tables['constraints'], ref, model.regions, R, 'beta')
    regions = simplify((section(q, R, model.maximum) for q in model.joint), M)
    _rows(tables['joint'], ref, regions, U, 'u')
    spans = exclusive(model)
    for i, s in enumerate(spans, 1):
        tables['exclusive'].append(dict(**ref, part=i, **span(s)))
    pieces = motion.profile(model.limits, model.maximum)
    for j, (t, line, i, sign) in enumerate(pieces, 1):
        tables['profiles'].append(dict(**ref, piece=j, **span(t), base=line.base, rate=line.rate,
            attained=int(not line.strict), transition=i, sign=sign))
    return pieces, first(spans)


def _effect(a, b):
    if a is None:
        return 'only scale' if b else 'neither'
    if b is None:
        return 'only fixed'
    if a.value != b.value:
        return 'fixed higher' if a.value > b.value else 'scale higher'
    if a.attained != b.attained:
        return 'fixed contact' if a.attained else 'scale contact'
    return 'same'


def _comparison(tables, name, checks, curves, cuts, pools):
    """Overlay both continua. Intersect the lines and retain singleton contacts."""
    levels = {ZERO, checks['fixed'].model.maximum}
    for mode, a in checks.items():
        if cuts[mode]:
            levels.add(cuts[mode].radius)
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
        indices, stages, extra = {}, [], []
        for mode, check in checks.items():
            j = _index(check.stages, b)
            stage = check.stages[j-1]
            stages.append(stage)
            if cuts[mode] and cuts[mode].admits(b):
                extra.append(mode)
            indices[mode+'_interval'] = j
            indices[mode+'_profile'] = _index(curves[mode], b)
            for pool, value in costs(stage.union, pools).items():
                indices[mode+'_'+pool] = value
        effect = _effect(*(check.model.upper(b) for check in checks.values()))
        a, d = stages
        if not extra:
            require(effect in ('neither', 'same'), 'same physical histories, different motion')
        tables['comparison'].append(dict(scenario=name, cell=i, **span(cell),
            exclusive=vector(extra) or 'neither', motion=effect,
            only_fixed=vector(sorted(set(a.tiles)-set(d.tiles))),
            only_scale=vector(sorted(set(d.tiles)-set(a.tiles))),
            same_union=int(a.union == d.union), **indices))
    return levels


def path(model, witness, b):
    """All possible corrections for these exact w. Physical z can move with u."""
    u = witness.correction
    w = tuple(step.w for step in witness.indicated)
    room = model.window(w)
    require(abs(u) <= b and room and contains(room, u), 'common translation')
    return dict(minus=witness.m, plus=witness.p, u=u, largest=_largest(witness),
                u_lo=room.lo, u_hi=room.hi, need=max(ZERO, room.lo, -room.hi))


def _step(model, witness, i):
    z, c, u = witness.steps[i].z, model.readings[i], witness.correction
    w, plus, minus = witness.indicated[i]
    change = z-witness.steps[i-1].z if i else None
    require(not i or change == w-witness.indicated[i-1].w, 'translation changed a difference')
    return dict(w=w, a_plus=plus, a_minus=minus, change=change, correction=u,
                residual=z-c-u if c is not None else None)


def _support(tables, key, model, b, box=SQUARE, witness=None):
    for what, spans in (('z', model.sections(b, box)), ('w', model.relative(b, box))):
        for i, parts in enumerate(spans, 1):
            if witness:
                v = witness.steps[i-1].z if what == 'z' else witness.indicated[i-1].w
                require(any(contains(s, v) for s in parts), 'witness outside '+what+' support')
            for j, s in enumerate(parts, 1):
                tables['positions'].append(dict(**key, coordinate=what, pair=i, part=j, **span(s)))
    parts = model.offsets(b, box)
    if witness:
        require(any(contains(s, witness.correction) for s in parts), 'lost common correction')
    for j, s in enumerate(parts, 1):
        tables['corrections'].append(dict(**key, part=j, **span(s)))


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
        tables['fits'].append(dict(**ref, end=label, **path(model, w, b)))
        for i, (z, x, y, plus, minus) in enumerate(w.steps, 1):
            tables['extremes'].append(dict(**ref, end=label, pair=i, zero=z, x_plus=x,
                x_minus=y, r_plus=plus, r_minus=minus, **_step(model, w, i-1)))
    for i, parts in enumerate(model.changes(b), 1):
        for j, s in enumerate(parts, 1):
            tables['changes'].append(dict(**ref, transition=i, part=j, **span(s)))
    _support(tables, dict(**ref, tile=0), model, b)


def _pieces(tables, ref, check, b, here, geometries, shared):
    model = check.model
    for n, rows_ in enumerate(here.bands, 1):
        tables['bands'].append(dict(**ref, band=n, **bounds(rows_)))
    cap = model.upper(b)
    for piece in here.pieces:
        key = dict(**ref, tile=piece.tile)
        start = len(tables['assignments'])
        record(tables, key, model.pairs, check.target.at(piece.m, piece.p), piece, geometries, shared)
        w = piece.witness
        for i, row in enumerate(tables['assignments'][start:]):
            row.update(_step(model, w, i))
        data = path(model, w, b)
        largest = data['largest']
        require(largest < cap.value or largest == cap.value and cap.attained, 'exceeded change limit')
        tables['pieces'].append(dict(**key, **data, feasible=int(piece.masks is not None)))
        _support(tables, key, model, b, check.tiles[piece.tile-1].box, w)


def _samples(tables, name, source, checks, levels, geometries, shared):
    fixed = checks['fixed'].model

    def at_zero(model):
        # Pin u before eliminating positions. Projecting first can leave
        # syntactically different but redundant bounds on m±p.
        return tuple(tuple(section(q, U, ZERO) for q in group) for group in model.options)

    values = levels | {(a+b)/2 for a, b in pairwise(sorted(levels))}
    if source.startswith(('A-middle', 'B-middle', 'B-open-', 'B-shared', 'four-counts',
                          'A-interval-ends', 'B-interval-ends')):
        values.update(map(F, ('.005', '.01', '.015', '.02', '.03', '.04', '.05', '.06')))
    if source in ('B-shared-line', 'B-shared', 'four-counts', 'half-open', 'conflict',
                  'A-middle-missing', 'B-middle-missing'):
        values.add(F(1, 10**18))
    for i, b in enumerate(sorted(x for x in values if x <= fixed.maximum), 1):
        for mode, check in checks.items():
            ref = dict(scenario=name, sample=i, mode=mode)
            model = check.model
            _motion(tables, ref, model, b)
            here = check.at(b)
            if not b and mode == 'scale':
                require(at_zero(model) == at_zero(fixed) and model.lower(b) == fixed.lower(b)
                        and model.upper(b) == fixed.upper(b) and model.sections(b) == fixed.sections(b)
                        and model.changes(b) == fixed.changes(b),
                        'β=0 recovery')
            tables['summary'].append(dict(**ref, beta=b, interval=1+check.stages.index(here.stage),
                state=here.state, bands=len(here.bands), pieces=len(here.pieces),
                feasible_pieces=sum(p.masks is not None for p in here.pieces),
                joint=here.joint.tile if here.joint else None, **masks_as_fields(here.union)))
            _pieces(tables, ref, check, b, here, geometries, shared)


def build(orders, geometries, certificates):
    tables = defaultdict(list)
    catalog = Catalog(tables, orders, certificates)
    require(list(map(fields, tables['scopes'])) == rows(437, 'scopes'), 'R437 scopes')
    archived = {(r['scenario'], int(r['tile'])): r for r in rows(437, 'tiles')}
    shared = {}
    for name, source, h, k, r, c, e, t in scenarios():
        inputs_for(tables, name, tuple(q.step for q in h), t)
        tables['cases'][-1].update(kappa=k, rho=r, source=source, epsilon=e, control=int(name in CONTROLS))
        for i, (obs, reading) in enumerate(zip(h, c, strict=True), -len(h)):
            tables['steps'][i].update(a_plus_lo=obs.plus[0], a_plus_hi=obs.plus[1],
                                      a_minus_lo=obs.minus[0], a_minus_hi=obs.minus[1],
                                      reading=reading)
        checks = compare(h, k, r, c, e, t)
        reverse = compare(h[::-1], k, r, c[::-1], e, t)
        old = before(original(h, k, r, c, e), t)
        fixed = checks['fixed'].model
        require((fixed.options, fixed.joint, fixed.regions, checks['fixed'].stages) ==
                (old.model.options, old.model.joint, old.model.regions, old.stages), 'R437 reduction')
        curves, cuts = {}, {}
        for mode, a in checks.items():
            require(a.stages == reverse[mode].stages, 'reversing the history changed decisions')
            curves[mode], cuts[mode] = _limits(tables, name, a)
            sweep(tables, name, a, catalog, certificates)
        for i, (box, masks) in enumerate(old.tiles, 1):
            starts = {mode: condition(a.cuts[i-1]) for mode, a in checks.items()}
            info = dict(feasible=int(masks is not None), **masks_as_fields(masks), **costs(masks, catalog.pools))
            previous = archived[source if name in CONTROLS else name, i]
            require(all(previous[k] == v for k, v in fields(info).items()), 'R437 masks')
            if name not in CONTROLS:
                require(previous['shared'] == starts['fixed'], 'R437 threshold')
            tables['tiles'].append(dict(scenario=name, tile=i, **axes(box), **starts, **info))
        levels = _comparison(tables, name, checks, curves, cuts, catalog.pools)
        _samples(tables, name, source, checks, levels, geometries, shared)
    require(len({r['scenario'] for r in tables['cases']}) == len(tables['cases']) == 271
            and len({r['source'] for r in tables['cases']}) == 98, 'R438 scenario inventory')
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
