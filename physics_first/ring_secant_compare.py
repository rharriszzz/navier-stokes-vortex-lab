"""R389. Carry the new direct charges through net, loop and two-reading decisions."""
from collections import Counter
from fractions import Fraction as F
from itertools import product

from .ring_agreement import STATES, Reading, compare
from .ring_direction_forward import AGREE, NORMAL
from .ring_gain import product_budget
from .ring_gain_forward import discrepancy
from .ring_loop import RESOLVED, l1
from .ring_mixed import upper
from .ring_outline import normalization
from .ring_outline_geometry import OFFSETS, labels
from .ring_radius import require
from .ring_retrace import ASSIGNMENTS, COMPARISONS, Difference, scaled, select, separation
from .ring_retrace_forward import projection
from .ring_secant import MOVED
from .ring_shear_inputs import saved
from .ring_sides import SIDES
from .ring_velocity_margins import outward


def direct_cost(first, second, length, cost, node, error, extra):
    """Charge both forward paths, the new secant and every comparison residual."""
    require(min(first, second, length, cost, node) > 0 and min(error, extra) >= 0,
            'missing direct costs')
    charge = upper(length*F(cost))
    return outward(first, second, charge, 2*node, error, extra), charge


def check_update(a, b, alternatives):
    """A wider or narrower cost can leave a test open but cannot reverse it."""
    require({a, b} != set(alternatives), 'contradictory decisions')


def measure(meta, patch, vectors, maps, tables):
    side = meta['side']
    u = patch.velocity
    speed = max(abs(float(v)) for w in u.values() for v in w)
    node = float(patch.nodes['full_charge'])
    for (i, j), q in vectors.items():
        norm = l1(q.value)
        terms = product_budget(norm, q.radius, speed, patch.radius, node)
        raw = projection(q.change, u, NORMAL[side])
        candidate = projection(q.value, u, NORMAL[side])
        for kind, stage, column in [('net', 'r383', 'forward_cost'), ('loop', 'r386', 'forward')]:
            data = maps[side, kind]
            old = data[i, j]
            r = saved('r387/sections', **meta, first=i, second=j, quantity=kind)
            require(old.value == raw[kind] and old.value == F(r['delta']), 'changed response')
            exact = q.step*candidate[kind]
            gap = discrepancy(raw[kind], exact, AGREE)
            costs = []
            for k in (i, j):
                ref = saved(stage+'/uncertainty', **meta, **labels(OFFSETS[k]))
                require((speed, patch.radius, node) == tuple(float(ref[c]) for c in
                        ('speed', 'velocity_error', 'node')), 'different speed or uncertainty')
                costs.append(float(ref[column]))
            extra = float(r['extra'])
            radius, charge = direct_cost(*costs, q.step, terms['product_cost'], node, gap, extra)
            data[i, j] = new = Difference(old.value, old.common, radius, old.separate)
            direction = new.direction('paired')
            check_update(direction, old.direction('paired'), RESOLVED)
            check_update(direction, old.direction('separate'), RESOLVED)
            tables['sections'].append(dict(**meta, first=i, second=j, quantity=kind, delta=old.value,
                secant=exact, error=gap, first_forward=costs[0], second_forward=costs[1],
                node=node, speed=speed, velocity_error=patch.radius, **terms, charge=charge,
                extra=extra, direct=radius, paired=old.paired, separate=old.separate,
                sign=direction, previous=old.direction('paired')))


def comparisons(site, row, scale, maps, tables, old, earlier, samples):
    factor, multiplier = normalization(row, scale)
    site_key = site['case'], str(site['width_mm'])
    readings = {}
    for k in range(25):
        obs = samples[*site_key, str(k)]
        readings[k] = Reading(F(obs['value']), F(obs['radius']))

    for i, j in COMPARISONS:
        coords = tuple(zip(ASSIGNMENTS[i], ASSIGNMENTS[j], strict=True))
        flow, signs, changed = [], [], 0
        for side, (a, b) in zip(SIDES, coords, strict=True):
            flow.append(select(maps[side, 'net'], a, b))
            loop = select(maps[side, 'loop'], a, b)
            signs.append(loop.direction('paired', a == b))
            changed += tuple(sorted((a, b))) in MOVED
        n = sum(v in RESOLVED for v in signs)
        f, g = flow
        p, e, value, err, _ = scaled(factor, scale, multiplier, f, g, 'paired')
        sep = separation(p, e)
        test = compare(readings[i], readings[j], g.value-f.value, F(f.paired)+F(g.paired))
        require(test['decision'] in STATES, 'unclassified overlap')
        for model in ('separate', 'paired'):
            key = *site_key, str(i), str(j), model
            before, prev = old[key], earlier[key]
            require(float(value) == float(before['delta_slowing']) and
                    float(p) == float(before['delta_pct']) and
                    test['percent'] == float(prev['percent']), 'changed central comparison')
            check_update(sep['two_points'], before['two_points'], ('above', 'below'))
            check_update(test['decision'], prev['decision'], ('incompatible', 'compatible'))
            for sign, side in zip(signs, SIDES, strict=True):
                check_update(sign, before[side+'_sign'], RESOLVED)
        if not changed:
            require(float(e) == float(before['pct_cost']) and F(prev['radius']) == test['radius']
                    and int(before['resolved']) == n, 'changed original comparison')
        require(before['outcomes'] != 'pass_pass' or
                (sep['two_points'] != 'above' and test['decision'] != 'incompatible'),
                'inconsistent passes')
        tables['comparisons'].append(dict(**site, first=i, second=j, direct_edges=changed,
            outcomes=before['outcomes'], facing_sign=signs[0], far_sign=signs[1],
            resolved=n, old_resolved=before['resolved'], delta_slowing=float(value),
            slowing_cost=float(err), delta_pct=float(p), pct_cost=float(e),
            old_points=before['two_points'], **sep, percent=test['percent'],
            low_percent=test['low_percent'], high_percent=test['high_percent'],
            margin_cost=test['radius'], old_band=prev['decision'], band=test['decision']))


def summary(rows):
    for key, old, labels_ in [('two_points', 'old_points', ('above', 'below', 'unresolved')),
                              ('band', 'old_band', STATES)]:
        for a, b in product(labels_, repeat=2):
            group = [r for r in rows if r[old] == a and r[key] == b]
            old_counts = Counter(int(r['old_resolved']) for r in group)
            counts = Counter(r['resolved'] for r in group)
            quiet = [r for r in group if r['resolved'] == 0]
            yield dict(test=key, previous=a, direct=b, total=len(group),
                       old_neither=old_counts[0], old_one=old_counts[1], old_both=old_counts[2],
                       neither=counts[0], one=counts[1], both=counts[2],
                       maps_neither=len({(r['case'], r['width_mm']) for r in quiet}),
                       pass_fail_neither=sum(r['outcomes'] == 'pass_fail' for r in quiet))
