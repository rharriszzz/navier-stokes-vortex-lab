"""R387. Verify crossing and tangential changes for every pair of tracings."""
from fractions import Fraction as F
from itertools import combinations

from .ring_direction_forward import AGREE, NORMAL
from .ring_gain import components
from .ring_gain_forward import discrepancy
from .ring_loop import distance, l1, tangent
from .ring_mixed import upper
from .ring_opposite_forward import controls, difference, forward
from .ring_outline_geometry import OFFSETS, labels
from .ring_outline_measure import PRIMARY
from .ring_radius import require
from .ring_retrace import Difference, EDGES, POSITIONS, charges
from .ring_shear_inputs import saved
from .ring_velocity_weights import contrast

QUANTITIES = ('net', 'loop')


def projection(w, u, sign):
    return {'net': sum(components(w, u)), 'loop': sum(components(tangent(w, sign), u))}


def secant(layout, i, j, u, sign):
    """Divided weights for different axes need their own signs and addresses."""
    require((i, j) in EDGES and sign in (-1, 1), 'invalid comparison')
    a, b = OFFSETS[i], OFFSETS[j]
    w = contrast(layout.weights[b][PRIMARY], layout.weights[a][PRIMARY])
    p, q = layout.divided[a], layout.divided[b]
    require(u.keys() == w.keys() == p.keys() == q.keys(), 'changed secant addresses')
    ta, tb = (F(sum(d), 500) for d in (a, b))
    require((ta or not l1(p)) and (tb or not l1(q)), 'fixed quotient')
    divided = {k: tuple(tb*F(y)-ta*F(x) for x, y in zip(p[k], q[k], strict=True)) for k in u}
    error = distance(w, divided)
    require(error == distance(tangent(w, sign), tangent(divided, sign)) and
            error < AGREE, 'secant vector')
    return projection(w, u, sign), projection(divided, u, sign), upper(error)


def check_paths(meta, vectors, patch, phase, key, tables):
    """Use each path's own cuts. Also integrate after subtracting on common arcs."""
    origin, method = key
    sign = NORMAL[meta['side']]
    u, g = patch.velocity, patch.fine
    paths = [vectors.forms[d].paths[key] for d in OFFSETS]
    fields = [forward(path, g) for path in paths]
    matches = []
    for i, d in enumerate(OFFSETS):
        old = saved('r383/integrals', **meta, **labels(d), origin=origin, method=method)
        require(sign == int(old['sign']), 'sign convention')
        w = vectors.weights[d][key]
        exact = projection(w, u, sign)
        require(exact['net'] == F(old['x'])+F(old['z']) and exact['loop'] == F(old['exact_loop']),
                'changed endpoint products')
        for k in QUANTITIES:
            discrepancy(getattr(fields[i], k), exact[k], AGREE)
        fixed = difference(paths[i], paths[i], g)
        require(fixed.net == fixed.loop == 0., 'identity on common arcs')
        matches.append(controls(paths[i], vectors.forms[d].shared[key], g, phase,
                                fields[i], fields[0]))

    checks = {k: {} for k in QUANTITIES}
    for i, j in EDGES:
        a, b = OFFSETS[i], OFFSETS[j]
        w = contrast(vectors.weights[b][key], vectors.weights[a][key])
        value = projection(w, u, sign)
        common = difference(paths[j], paths[i], g)
        reverse = difference(paths[i], paths[j], g)
        drift = {k: max(matches[h][k] for h in (i, j)) for k in ('drift', 'relabeled', 'matched_error')}
        for k in QUANTITIES:
            separate = F(getattr(fields[j], k))-F(getattr(fields[i], k))
            direct, rev = F(getattr(common, k)), F(getattr(reverse, k))
            checks[k][i, j] = dict(value=value[k], separate=separate, common=direct,
                direct_error=discrepancy(separate, value[k], AGREE),
                common_error=discrepancy(direct, value[k], AGREE),
                reverse_error=discrepancy(rev, -direct, AGREE), closure_error=0.)
            tables['projections'].append(dict(**meta, origin=origin, method=method,
                quantity=k, first=i, second=j, value=value[k], direct=float(separate),
                common=float(direct), reverse=float(rev), **drift))
    for k in QUANTITIES:
        values = checks[k]
        for i, j, h in combinations(POSITIONS, 3):
            sides = [values[e] for e in ((i, j), (j, h), (i, h))]
            def residual(name):
                x, y, z = [a[name] for a in sides]
                return x+y-z
            require(residual('value') == residual('separate') == 0, 'path triangle')
            closure = discrepancy(residual('common'), 0, AGREE)
            for row in sides:
                row['closure_error'] = max(row['closure_error'], closure)
            tables['triangles'].append(dict(**meta, origin=origin, method=method, quantity=k,
                i=i, j=j, h=h, product=residual('value'), direct=residual('separate'),
                common_error=closure))
    return checks


def compare_section(sample, side, vectors, patch, tables):
    meta = dict(case=sample.name, width_mm=sample.width, side=side)
    all_checks = {k: check_paths(meta, vectors, patch, sample.phase, k, tables)
                  for k in vectors.forms[OFFSETS[0]].shared}
    budgets = {}
    for i, d in enumerate(OFFSETS):
        for k, stage, col in [('net', 'r383', 'paired_cost'), ('loop', 'r386', 'paired')]:
            r = saved(stage+'/uncertainty', **meta, **labels(d))
            budgets[k, i] = float(r[col]), float(r['endpoint'])

    edges = {k: {} for k in QUANTITIES}
    for i, j in EDGES:
        exact, divided, error = secant(vectors, i, j, patch.velocity, NORMAL[side])
        for k in QUANTITIES:
            item = all_checks[PRIMARY][k][i, j]
            require(exact[k] == item['value'], 'different subtraction')
            residuals = {name: max(r[k][i, j][name+'_error'] for r in all_checks.values())
                         for name in ('direct', 'common', 'reverse', 'closure')}
            qerror = discrepancy(exact[k], divided[k], AGREE)
            paired, separate, extra = charges(budgets[k, i], budgets[k, j], qerror, **residuals)
            value = edges[k][i, j] = Difference(exact[k], item['common'], paired, separate)
            require(value.reverse().reverse() == value, 'reversal')
            signs = {m+'_sign': value.direction(m) for m in ('paired', 'separate')}
            if i == 0 and k == 'loop':
                old = saved('r386/loops', **meta, **labels(OFFSETS[j]))
                require(all(old[name] == state for name, state in signs.items()),
                        'baseline circulation comparison')
            require(set(signs.values()) != {'positive', 'negative'}, 'conflicting signs')
            tables['sections'].append(dict(**meta, first=i, second=j, quantity=k,
                delta=value.value, common=value.common, divided=divided[k],
                weight_error=error, divided_error=qerror, extra=extra,
                **{name+'_error': v for name, v in residuals.items()},
                paired=paired, separate=separate, **signs))
    return edges
