"""Compare the zero-shift derivative with the finite responses, without refitting."""
from collections import Counter
from fractions import Fraction as F

from .ring_agreement_check import index
from .ring_flight import MODELS, SPEED, Observation
from .ring_flight_check import choose, difference, rows, sections, vector
from .ring_gain import AXES
from .ring_loop import RESOLVED, strict_sign
from .ring_mixed import upper
from .ring_parity import UNIT, combine, direction, report, rotate
from .ring_radius import require
from .ring_retrace import ASSIGNMENTS, COMPARISONS, EDGES
from .ring_sides import SIDES


def inputs():
    return {name: index(rows(k, name), 'case width_mm '+columns) for k, name, columns in
            [(391, 'vectors', 'source axis model'), (390, 'sections', 'side first second'),
             (390, 'assignments', 'first second'), (390, 'comparisons', 'first second')]}


def response(sides):
    f, b = (sides[k] for k in SIDES)
    pairs = list(zip(f, b, strict=True))
    require(len(pairs) == 2, 'axes')
    return dict(**sides, relative=tuple(combine((F(1, 2), u), (F(1, 2), v)) for u, v in pairs),
                mean=tuple(u.minus(v) for u, v in pairs))


def compare(local, finite):
    """Both have numerical costs. The finite change is observed minus its reference."""
    prediction = report(local, 'direct')
    discrepancy = finite.minus(local)
    row = dict(predicted=local.value, cost=local.direct, low=prediction['low'], high=prediction['high'],
               sign=prediction['sign'], observed=finite.value, residual=discrepancy.value,
               upper_abs=upper(abs(discrepancy.value)+4*discrepancy.direct))
    for m in MODELS:
        row[m] = getattr(finite, m)
        row[m+'_sign'] = direction(finite, m)
        row[m+'_residual'] = direction(discrepancy, m)
    return row


def vectors(site, combined, prior, tables):
    for source, (x, z) in combined.items():
        for tag, value in zip((*AXES, 'flight', 'perpendicular'), (x, z, *rotate(x, z)), strict=True):
            previous = [prior[site['case'], site['width_mm'], source, tag, m] for m in MODELS]
            target = SPEED if tag == 'flight' and source != 'mean' else F(0)
            require(all(F(r['target']) == target and r['center'] == previous[0]['center']
                        for r in previous), 'projection')
            other = Observation(F(previous[0]['center']), *(F(r['cost']) for r in previous))
            result = compare(value, other)
            require(all(r['sign'] == result[m+'_sign'] for r, m in zip(previous, MODELS, strict=True)),
                    'prior vector sign')
            tables['vectors'].append(dict(**site, source=source, axis=tag, **result, target=target,
                against_target=strict_sign(value.value-target, value.direct)['sign'],
                finite_target=previous[0]['against_target']))


def net(s, i, j):
    """Actual displacement in mm. Positive response means less outward flow."""
    require(i in range(5) and j in range(5), 'unlisted position')
    return combine(*((-UNIT*x, y) for x, y in zip(vector(i, j), s, strict=True)))


def predict(combined, i, j):
    require(i in range(25) and j in range(25), 'unlisted assignment')
    (f, b), (g, c) = ASSIGNMENTS[i], ASSIGNMENTS[j]
    front = net(combined['facing'], f, g)
    back = net(combined['far'], b, c)
    return back.minus(front)


def check(previous, estimate, finite):
    require(F(previous['observed']) == finite.value, 'original difference')
    row = compare(estimate, finite)
    for m in MODELS:
        require(F(previous[m]) == row[m] and previous[m+'_sign'] == row[m+'_sign'], 'finite cost')
    return row


def evaluate(site, sides, prior, tables):
    combined = response(sides)
    vectors(site, combined, prior['vectors'], tables)
    maps = sections(site, dict(sections=[]))
    site_key = site['case'], site['width_mm']
    for side in SIDES:
        for i, j in EDGES:
            before = prior['sections'][*site_key, side, str(i), str(j)]
            value = net(sides[side], i, j)
            require(value.reverse() == net(sides[side], j, i), 'reverse section')
            row = check(before, value, choose(maps[side], i, j))
            tables['sections'].append(dict(**site, side=side, first=i, second=j,
                                            circular=before['predicted'], **row))
    for i, j in ((0, 0), *COMPARISONS):
        actual, _, x, z = difference(i, j, maps)
        a, b = ASSIGNMENTS[i]
        c, d = ASSIGNMENTS[j]
        mean = tuple(F(u+v, 2) for u, v in zip(vector(a, c), vector(b, d), strict=True))
        local = predict(combined, i, j)
        rel = combine(*((u*UNIT, v) for u, v in zip((x, z), combined['relative'], strict=True)))
        common = combine(*((u*UNIT, v) for u, v in zip(mean, combined['mean'], strict=True)))
        require(rel.value+common.value == local.value and rel.direct+common.direct >= local.direct,
                'mean derivative')
        require(local.reverse() == predict(combined, j, i) and
                predict(combined, 0, j).value-predict(combined, 0, i).value == local.value,
                'prediction order or closure')
        key = *site_key, str(i), str(j)
        previous = prior['assignments' if not i else 'comparisons'][key]
        row = dict(**site, first=i, second=j, relative=rel.value, common=common.value,
                   circular=previous['predicted'], **check(previous, local, actual))
        if not i:
            tables['assignments'].append(dict(**row, decision=previous['decision']))
        if i != j:
            old = prior['comparisons'][key]
            require(check(old, local, actual)['observed'] == row['observed'], 'pair change')
            tables['comparisons'].append(dict(**row, outcomes=old['outcomes'], band=old['band'],
                two_points=old['two_points'], resolved=old['resolved']))


def summary(tables):
    for key in ('vectors', 'sections', 'assignments', 'comparisons'):
        groups = {'all': tables[key]}
        if key == 'comparisons':
            groups.update({name: [r for r in tables[key] if bool(float(r['circular'])) == nonzero]
                           for name, nonzero in [('common', False), ('relative', True)]})
        for group, records in groups.items():
            for m in MODELS:
                counts = Counter((r['sign'] in RESOLVED, r[m+'_sign'] in RESOLVED) for r in records)
                opposite = sum({r['sign'], r[m+'_sign']} == set(RESOLVED) for r in records)
                yield dict(table=key, group=group, model=m, total=len(records),
                    fixed=sum(r['sign'] == 'fixed' for r in records), both=counts[True, True],
                    local_only=counts[True, False], observed_only=counts[False, True],
                    neither=counts[False, False], opposite=opposite,
                    clear_residual=sum(r[m+'_residual'] in RESOLVED for r in records),
                    max_abs=float(max(abs(r['residual']) for r in records)),
                    max_with_cost=upper(max(abs(r['residual'])+4*(r[m]+r['cost']) for r in records)))
