"""Check all ordered pairs at fixed velocities by interpolation and by projection."""
from fractions import Fraction as F

from .ring_direction_forward import AGREE, METHODS
from .ring_far import ORIGINS
from .ring_gain_forward import discrepancy
from .ring_map_check import SETTINGS
from .ring_mixed import upper
from .ring_opposite_forward import controls, difference, forward
from .ring_outline_difference import step
from .ring_outline_geometry import OFFSETS, ZERO, labels
from .ring_outline_measure import PRIMARY
from .ring_outline_weights import order, route
from .ring_pairs import PAIRS, assignment, corner
from .ring_radius import require
from .ring_radius_check import read
from .ring_shear_inputs import saved
from .ring_sides import SIDES
from .ring_velocity_sites import common_values, response
from .ring_velocity_weights import contrast


def divided_pair(a, b, front, back, weights, baseline, values):
    """The two divided vectors use their own axis and signed step in cells."""
    require(front.keys() | back.keys() == weights.keys() == baseline.keys() == values.keys(),
            'incomplete divided vector')
    ta, tb = (step(d)[1] if d != ZERO else F(0) for d in (a, b))
    zero = (0., 0.)
    change, product = {}, {}
    for k in values:
        q, r = front.get(k, zero), back.get(k, zero)
        require(len(q) == len(r) == 2 and (ta or not any(q)) and (tb or not any(r)),
                'invalid divided weight at fixed outline')
        product[k] = tuple(ta*F(x)-tb*F(y) for x, y in zip(q, r, strict=True))
        change[k] = tuple(x-y for x, y in zip(weights[k], baseline[k], strict=True))
    distance = upper(sum(abs(change[k][i]-product[k][i]) for k in values for i in (0, 1)))
    require(distance < AGREE, 'divided coefficient error')
    exact, divided = response(change, values), response(product, values)
    return dict(delta=exact, divided=divided, weight_error_mm=distance,
                product_error=discrepancy(divided, exact, AGREE))


def integrate_sections(patches, layouts, key, previous):
    """Integrate each distinct section once, on its own cuts at this resolution."""
    origin, name = key
    field, errors, old = {}, {}, {}
    for side in SIDES:
        grid = patches[side].grids[SETTINGS.get(name, SETTINGS['fine']).source]
        for off in OFFSETS:
            path = layouts[side].forms[off].paths[origin, route(name)]
            value = field[side, off] = forward(path, grid, order(name))
            prior = previous.pop((side, *off, origin, name))
            old[side, off] = F(float(prior['net']))
            errors[side, off] = {
                side+'_error': discrepancy(value.net, old[side, off], AGREE),
                side+'_loop_error': discrepancy(value.loop, float(prior['loop']), AGREE)}
    return field, errors, old


def common_arcs(meta, patches, layouts, sample, key, field, tables):
    """Subtract first on a common path. For matched controls move both grids alike."""
    changes = {}
    for d in OFFSETS:
        checks = []
        for side in SIDES:
            forms = layouts[side].forms
            split, base = forms[d].paths[key], forms[ZERO].paths[key]
            grid = patches[side].fine
            checks.append(controls(split, forms[d].shared[key], grid, sample.phase,
                                   field[side, d], field[side, ZERO]))
            change = difference(split, base, grid)
            changes[side, d] = F(change.net)
            section = saved('r383/integrals', **meta, side=side, **labels(d),
                            origin=key[0], method=key[1])
            discrepancy(change.net, F(section['delta']), AGREE)
            discrepancy(field[side, d].loop, F(section['exact_loop']), AGREE)
            discrepancy(change.loop, F(field[side, d].loop)-F(field[side, ZERO].loop), AGREE)
        matched = F(checks[0]['matched_net'])-F(checks[1]['matched_net'])
        zero = F(field['facing', ZERO].net)-F(field['far', ZERO].net)
        tables['translations'].append(dict(**meta, **labels(d), origin=key[0], method=key[1],
            matched_net=float(matched), baseline=float(zero),
            matched_gap=discrepancy(matched, zero, AGREE),
            **{k: max(c[k] for c in checks) for k in ('matched_error', 'drift', 'relabeled')}))
    return changes


def project(meta, key, parts, layouts, values, original, direct, changes, tables):
    """Calculate all 25 signed products before checking their mixed differences."""
    f, g = parts['facing'], parts['far']
    weights = {(a, b): contrast(f[a].weights[key], g[b].weights[key]) for a, b in PAIRS}
    result = {pair: response(w, values) for pair, w in weights.items()}
    base = result[ZERO, ZERO]
    require(base == sum(original), 'changed unshifted projection')
    for a, b in PAIRS:
        net, w = result[a, b], weights[a, b]
        require(net == f[a].net[key]-g[b].net[key], 'signed node product')
        residual = corner(result, a, b)
        require(residual == 0, 'four-corner node product')
        delta = net-base
        direct_change = direct[a, b]-direct[ZERO, ZERO]
        common = changes['facing', a]-changes['far', b]
        previous = F(f[a].common[key])-F(g[b].common[key])
        fields = dict(**meta, **assignment(a, b), nodes=len(values))
        tables['projections'].append(dict(**fields, origin=key[0], method=key[1],
            net=net, delta=delta, corner=residual, forward=float(direct[a, b]),
            forward_delta=float(direct_change), common_delta=float(common),
            net_error=discrepancy(net, direct[a, b], AGREE),
            delta_error=discrepancy(delta, direct_change, AGREE),
            common_error=discrepancy(delta, common, AGREE),
            prior_error=discrepancy(common, previous, AGREE)))
        if key == PRIMARY:
            row = divided_pair(a, b, layouts['facing'].divided[a], layouts['far'].divided[b],
                               w, weights[ZERO, ZERO], values)
            require(row['delta'] == delta, 'change at divided addresses')
            tables['divided'].append(dict(**fields, **row))


def check_pairs(sample, patches, layouts, parts, original, tables):
    """Compare both origins and every source, path, level and Gauss setting."""
    meta = dict(case=sample.name, width_mm=sample.width)
    values = common_values({side: p.velocity for side, p in patches.items()})
    previous = {(r['side'], int(r['dx_um']), int(r['dz_um']), r['origin'], r['setting']): r
                for r in read('r383/forward.csv')
                if r['case'] == sample.name and float(r['width_mm']) == sample.width}
    for origin in ORIGINS:
        for name in (*SETTINGS, 'gauss_4', 'gauss_8', 'independent'):
            key = origin, name
            field, errors, old = integrate_sections(patches, layouts, key, previous)
            net = {(a, b): F(field['facing', a].net)-F(field['far', b].net) for a, b in PAIRS}
            # Test the individually rounded contrasts as reported, too.
            rounded = {p: float(n) for p, n in net.items()}
            for a, b in PAIRS:
                x, y = ('facing', a), ('far', b)
                require(corner(net, a, b) == 0, 'four-corner forward integrals')
                tables['forward'].append(dict(**meta, **labels(a), far_dx_um=b[0], far_dz_um=b[1],
                    origin=origin, setting=name, facing=field[x].net, far=field[y].net,
                    contrast=rounded[a, b], **errors[x], **errors[y],
                    contrast_error=discrepancy(net[a, b], old[x]-old[y], AGREE),
                    corner_error=discrepancy(corner(rounded, a, b), 0, AGREE)))
            if name in METHODS:
                changes = common_arcs(meta, patches, layouts, sample, key, field, tables)
                project(meta, key, parts, layouts, values, original[key], net, changes, tables)
    require(not previous, 'unmatched R383 forward integral')
