"""R394. Check every converted product by applying tangent weights to the original field."""
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction as F

from . import ring_remainder_measure, ring_remainder_weights, ring_tangent_weights
from .ring_direction_forward import AGREE, NORMAL
from .ring_far import ORIGINS
from .ring_gain import AXES, components
from .ring_gain_forward import discrepancy, relabel
from .ring_loop import tangent
from .ring_map_check import SETTINGS
from .ring_mixed import H
from .ring_outline_geometry import OFFSETS
from .ring_outline_weights import TRIALS, geometry, order, route
from .ring_radius import require
from .ring_radius_check import read
from .ring_remainder import PARTS, forward
from .ring_remainder_measure import FIXED, Shift, scalar
from .ring_signal import along, measure, rotate
from .ring_tangent_compare import net
from .ring_velocity_margins import outward
from .ring_velocity_weights import gather


def verify(tables, stage):
    """A signed permutation preserves every absolute weight radius and moment check."""
    require(set(tables) == {'identities', 'weights', 'weight_costs', 'radii', 'moments', 'refinements'},
            'missing geometry evidence')
    for name, current in tables.items():
        previous = read(f'r{stage}/{name}.csv')
        for old, new in zip(previous, current, strict=True):
            require(old == {k: str(v) if v is not None else '' for k, v in new.items()},
                    f'changed geometry {stage} {name}')
        yield dict(stage=stage, table=name, checked=len(current))


def resolve(outline, sample, grid, geometry_tables):
    slope = ring_tangent_weights.resolve(outline, sample, grid, geometry_tables[392])
    curves = ring_remainder_weights.resolve(outline, sample, grid, geometry_tables[393])
    layouts = geometry(outline, grid, dict(case=sample.name, side=outline.side), defaultdict(list))
    tangents = {i: {} for i in curves}
    for i, form in curves.items():
        for (o, n), arc in form.paths.items():
            key = o, route(n)
            a, b = slope.paths[key], layouts[OFFSETS[i]].paths[key]
            dl = measure(a, b, arc, order(n))
            # The new path is used only for direct tangential evaluation.
            tangents[i][o, n] = replace(arc, measure=dl)
    return slope, curves, tangents


def check_tangent(form, patch, sample, side, rows, paths=None):
    """Forward and nodal checks in original components, before converting to flow."""
    derivative = paths is None
    names = AXES if derivative else PARTS
    field = 'axis' if derivative else 'part'
    direct = 'normal' if derivative else 'direct'
    index = {(r['origin'], r['setting'], r[field], r['component']): r for r in rows}
    require(len(index) == len(rows) == len(ORIGINS)*len(TRIALS)*4, 'component count')
    sign = NORMAL[side]
    extra = defaultdict(list)
    for o in ORIGINS:
        for n in TRIALS:
            u = patch.grids[SETTINGS[n].source] if n in SETTINGS else patch.fine
            if n == 'relabeled':
                u = relabel(u, sample.phase)
            if derivative:
                contribution, _ = along(form.paths[o, route(n)], u, order(n))
            else:
                contribution = forward(paths[o, n], u.u)
            velocity = gather(form.keys, u.u)
            for a, name in enumerate(names):
                raw = gather(form.keys, form.values[o, n][a])
                dots = components(tangent(raw, sign), velocity)
                for c, axis in enumerate(AXES):
                    row = index[o, n, name, axis]
                    # A rotated x component originates from z, and conversely.
                    require(row['product'] == dots[1-c], 'rotated product')
                    check = contribution[a, 1-c]
                    gap = discrepancy(check, row[direct], AGREE)
                    extra[a, c].append(gap)
                    row.update(original=AXES[1-c], tangent=check, difference=gap)
    return [outward(max(extra[a, 0]), max(extra[a, 1])) for a in range(2)]


def extend(item, cost):
    return scalar(item.value, item.direct+cost)


def measure_section(site, side, sample, patch, forms, previous, tables):
    key = site['case'], site['width_mm'], side
    slope, curves, paths = forms
    v = rotate(patch, NORMAL[side])
    work = defaultdict(list)
    raw = ring_tangent_weights.measure(site, side, sample, v, slope, work)
    add = check_tangent(slope, patch, sample, side, work['forward'])
    slopes = tuple(extend(x, F(e)/F(H)) for x, e in zip(raw, add, strict=True))
    for row, e, x in zip(work['uncertainty'], add, slopes, strict=True):
        row.update(tangent=e, full_cost=x.direct)
    for name, rows in work.items():
        tables['slope_'+name].extend(rows)

    parts = {0: FIXED}
    for i, form in curves.items():
        work = defaultdict(list)
        measured = F(previous[*key, '0', str(i), 'loop']['delta'])
        predicted = net(slopes, 0, i).value
        ref = dict(observed=measured, predicted=predicted, residual=measured-predicted)
        meta = dict(**site, side=side, position=i)
        raw = ring_remainder_measure.measure(meta, sample, v, form, ref, work)
        extra = check_tangent(form, patch, sample, side, work['forward'], paths[i])
        enlarged = [extend(x, F(e)*form.scale)
                    for x, e in zip((raw.smooth, raw.jump), extra, strict=True)]
        joint = extend(raw.remainder, sum(map(F, extra))*form.scale)
        parts[i] = Shift(*enlarged, joint)
        for row, e, item in zip(work['uncertainty'], extra, enlarged, strict=True):
            row.update(tangent=e, full_cost=item.direct)
        work['moves'][0].update(full_cost=joint.direct)
        for name, rows in work.items():
            tables[name].extend(rows)
    return slopes, parts
