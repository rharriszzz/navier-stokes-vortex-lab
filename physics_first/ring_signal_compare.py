"""R394. Keep each earlier uncertainty model intact beside the new calculation."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product

from .ring_agreement import PATHS, STATES, Reading, compare
from .ring_agreement_check import index
from .ring_direction import down
from .ring_flight import CIRCULATION, MODELS
from .ring_flight_check import rows
from .ring_loop import RESOLVED, strict_sign
from .ring_mixed import upper
from .ring_outline import normalization
from .ring_outline_geometry import OFFSETS
from .ring_parity import direction
from .ring_radius import require
from .ring_remainder_compare import delta, report
from .ring_retrace import (ASSIGNMENTS, COMPARISONS, EDGES, ORDER, Difference, outcomes,
                           scaled, select, separation)
from .ring_secant_compare import check_update
from .ring_sides import SIDES
from .ring_tangent_compare import net


def references():
    return {k: index(rows(stage, name), 'case width_mm '+cols) for k, stage, name, cols in [
        ('circulation', 386, 'loops', 'side dx_um dz_um'),
        ('initial', 387, 'sections', 'side first second quantity'),
        ('assignments', 387, 'assignments', 'index model'),
        ('pairs', 387, 'comparisons', 'first second model'),
        ('readings', 388, 'readings', 'index'),
        ('agreements', 388, 'comparisons', 'first second model'),
        ('direct', 389, 'sections', 'side first second quantity'),
        ('earlier', 389, 'comparisons', 'first second'),
        ('flow', 393, 'sections', 'side first second'),
        ('full', 393, 'comparisons', 'first second')]}


def budget(value, cost, old):
    require(value == F(old['delta']) and cost > 0, 'changed section center or invalid cost')
    extra = F(float(old['extra']))
    require(extra >= abs(F(old['common'])-value), 'missing common path residual')
    return Difference(value, F(old['common']), cost+extra, F(float(old['separate'])))


def edges(site, side, slopes, parts, prior, tables):
    data = {'loop': {}, 'net': {}}
    for i, j in EDGES:
        k = site['case'], site['width_mm'], side, str(i), str(j)
        flow, old = prior['flow'][k], prior['initial'][*k, 'loop']
        origin = prior['initial'][*k, 'net']
        across = budget(F(flow['observed']), F(flow['combined_cost']), origin)
        data['net'][i, j] = across
        local = net(slopes, i, j)
        r = delta(parts, i, j)
        require(net(slopes, j, i) == local.reverse()
                and delta(parts, j, i).remainder == r.remainder.reverse(), 'loop reversal')
        value = local.value+r.remainder.value
        change = budget(value, local.direct+r.remainder.direct, old)
        data['loop'][i, j] = change
        if not i:
            ref = prior['circulation'][*k[:3], *map(str, OFFSETS[j])]
            require(float(value) == float(ref['change']), 'different R386 reading')
        for mapping in data.values():
            require(select(mapping, 0, j).value-select(mapping, 0, i).value == mapping[i, j].value,
                    'section closure')
        result = strict_sign(value, change.paired)
        saved = {}
        for m in MODELS:
            source = prior['direct'][*k, 'loop'] if m == 'direct' and i else old
            cost = F(float(source[m if m in source else 'paired']))
            previous = strict_sign(value, cost)['sign']
            label = 'sign' if source is not old else ('paired' if m == 'direct' else m)+'_sign'
            require(source[label] == previous, 'changed loop decision')
            check_update(result['sign'], previous, RESOLVED)
            saved[m], saved[m+'_sign'] = cost, previous
        tables['sections'].append(dict(**site, side=side, first=i, second=j, local=local.value,
            local_cost=local.direct, local_sign=direction(local), **report(r), observed=value,
            residual=F(float(old['extra'])), cost=change.paired, sign=result['sign'],
            low=down(value-4*change.paired), high=upper(value+4*change.paired),
            gap=result['strict_gap'], ppm=float(abs(value)*10**6/CIRCULATION),
            **saved, net=across.value, net_cost=across.paired, net_residual=F(float(origin['extra']))))
    return data


def select_pair(data, i, j):
    require(0 <= i <= j < 25, 'assignment order')
    fields, flow = {}, []
    signs = []
    for side, a, b in zip(SIDES, ASSIGNMENTS[i], ASSIGNMENTS[j], strict=True):
        change = select(data[side]['loop'], a, b)
        sign = change.direction('paired', a == b)
        fields.update({side: change.value, side+'_cost': change.paired, side+'_sign': sign})
        signs.append(sign)
        flow.append(select(data[side]['net'], a, b))
    fields.update(resolved=sum(s in RESOLVED for s in signs), fixed=signs.count('fixed'))
    return fields, flow


def earlier(prior, key, loops, test, sep):
    history = {}
    for model in MODELS:
        if model == 'direct':
            a = b = prior['earlier'][key]
        else:
            a, b = prior['pairs'][*key, model], prior['agreements'][*key, model]
        state = b['band'] if model == 'direct' else b['decision']
        require(float(b['percent']) == test['percent'], 'changed central ratio')
        check_update(test['decision'], state, STATES[:2])
        check_update(sep['two_points'], a['two_points'], PATHS[:2])
        for side in SIDES:
            check_update(loops[side+'_sign'], a[side+'_sign'], RESOLVED)
        history[model+'_resolved'] = int(a['resolved'])
        if model == 'separate':
            history['separate_outcomes'] = a['outcomes']
        else:
            require(a['outcomes'] == prior['full'][key]['outcomes'], 'paired accuracy labels')
        history[model+'_band'] = state
        history[model+'_points'] = a['two_points']
    return history


def comparisons(site, row, scale, data, prior, tables):
    key = site['case'], site['width_mm']
    factor, s = normalization(row, scale)
    measurements, decisions, separate_labels = [], [], []
    for i in range(25):
        desc = prior['readings'][*key, str(i)]
        measurements.append(Reading(F(desc['value']), F(desc['radius'])))
        original = prior['assignments'][*key, str(i), 'paired']
        separate = prior['assignments'][*key, str(i), 'separate']
        loops, _ = select_pair(data, 0, i)
        decisions.append(original['decision'])
        separate_labels.append(separate['decision'])
        tables['assignments'].append(dict(**site, index=i, decision=original['decision'],
            pct=original['pct'], previous=int(original['resolved_from_original']),
            separate_decision=separate['decision'], separate=int(separate['resolved_from_original']),
            **loops))

    for i, j in COMPARISONS:
        case = *key, str(i), str(j)
        before, full = prior['earlier'][case], prior['full'][case]
        loops, (f, b) = select_pair(data, i, j)
        change = b.value-f.value
        cost = F(b.paired)+F(f.paired)
        require(change == F(full['observed']) and cost >= F(full['combined_cost']),
                'full across-flow change')
        test = compare(measurements[i], measurements[j], change, cost)
        pct, radius, slowing, e, terms = scaled(factor, scale, s, f, b, 'paired')
        sep = separation(pct, radius)
        category = outcomes(decisions[i], decisions[j])
        require(category == before['outcomes'] == full['outcomes']
                and float(slowing) == float(before['delta_slowing'])
                and float(pct) == float(before['delta_pct']), 'changed comparison')
        require(category != 'pass_pass' or
                (test['decision'] != 'incompatible' and sep['two_points'] != 'above'),
                'inconsistent passes')
        prior_tests = earlier(prior, case, loops, test, sep)
        require(prior_tests['separate_outcomes'] == outcomes(separate_labels[i], separate_labels[j]),
                'separate accuracy labels')
        if i == 0:
            assignment = tables['assignments'][j-25]
            require(all(assignment[k] == v for k, v in loops.items())
                    and assignment['previous'] == prior_tests['paired_resolved']
                    == prior_tests['direct_resolved'], 'different original comparison')
        tables['comparisons'].append(dict(**site, first=i, second=j, outcomes=category, **loops,
            **prior_tests, **sep, band=test['decision'], percent=test['percent'],
            low_percent=test['low_percent'], high_percent=test['high_percent'], change=change,
            change_cost=cost, sum_cost=test['sum_cost'], margin_cost=test['radius'],
            delta_slowing=slowing, slowing_cost=e, delta_pct=pct, pct_cost=radius,
            section_cost=terms['section_cost'], scale_cost=terms['scale_cost'],
            common_residual=terms['residual']))


def counts(group, label, records, earlier):
    old = Counter(r[earlier] for r in records)
    new = Counter(r['resolved'] for r in records)
    return dict(group=group, label=label, total=len(records), old_neither=old[0],
        old_one=old[1], old_both=old[2], neither=new[0], one=new[1], both=new[2],
        gained=sum(r['resolved'] > 0 == r[earlier] for r in records),
        lost=sum(r[earlier] > 0 == r['resolved'] for r in records),
        maps_neither=len({(r['case'], r['width_mm']) for r in records if not r['resolved']}))


def summary(tables):
    for label in ORDER:
        group = [r for r in tables['assignments'] if r['decision'] == label]
        yield counts('original', label, group, 'previous')
    data = tables['comparisons']
    yield counts('comparisons', 'all', data, 'direct_resolved')
    labels = [outcomes(i, j) for i, j in combinations_with_replacement(ORDER, 2)]
    for group, names in [('outcomes', labels), ('two_points', PATHS), ('band', STATES)]:
        for label in names:
            selected = [r for r in data if r[group] == label]
            yield counts(group, label, selected, 'direct_resolved')


def transitions(records):
    for label, tag, states in [('band', 'band', STATES), ('two_points', 'points', PATHS)]:
        for model, old, new in product(MODELS, states, states):
            group = [r for r in records if r[model+'_'+tag] == old and r[label] == new]
            yield dict(model=model, previous=old, **counts(label, new, group, model+'_resolved'))
