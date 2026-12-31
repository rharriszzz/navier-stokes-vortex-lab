"""R435. Read the printed table and every actual example in all 88 selections."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
import re

from physics_first.ring_lag_sequence_query import Target, calibration, query
from tests import ring_lag_sequence_oracle as proof
from tests.ring_lag_edges_reader import entries, parse
from tests.ring_lag_mismatch_reader import MISSING, cut
from tests.ring_lag_steps_reader import read_details, take
from tests.ring_lag_zero_reader import TERMS, arguments, geometry_ids, header, intervals, tile_list
from tests.test_ring_lag_edges_archive import possible_offsets
from tests.test_ring_lag_mismatch_archive import box
from tests.test_ring_lag_sequence_archive import (
    COUNTS, MODES, accepts, answer, archived, band, edges, group, ids, interval, model, numbers,
    branches, radius, rows, sample, scope, span, tiles,
)

HEADINGS = ('One sequence and one band', 'Control · tight edge intervals', 'Control · closed edge intervals')


def inputs(lines, name, history, k, t, choice, counts):
    r = re.fullmatch(r'ρ = (\S+) · change per transition Δ in \[0, (\S+)\]', next(lines))
    if not r or F(r[1]) != radius(name) or F(r[2]) != 2*radius(name):
        raise ValueError('wrong radius or change domain')
    header(lines, history, k, t, choice, counts)


def heading(lines, mode):
    take(lines, HEADINGS[MODES.index(mode)])
    if mode != 'ordered':
        take(lines, '  Independent edge intervals can include settings outside the history.')


def at(lines, d, state, regions):
    line = re.fullmatch('At Δ = '+r'(\S+) · (.+)', next(lines))
    if not line or F(line[1]) != d or line[2] != state:
        raise ValueError('wrong fixed change or status')
    for i, q in enumerate(regions, 1):
        title, terms = next(lines).split(' · ')
        if title != f'  Region {i}':
            raise ValueError('wrong region')
        found = []
        for term in terms.split(', '):
            variables, sign, value = term.split()
            a, b = TERMS[variables]
            if sign not in ('<', '>', '≤', '≥'):
                raise ValueError('wrong inequality')
            j = 1 if sign in ('<', '≤') else -1
            found.append((j*a, j*b, j*F(value), sign in ('<', '>')))
        if sorted(found) != sorted(band(q)):
            raise ValueError('wrong printed band', found, q)


def assignments(lines, history, k, rho, d, m, p, counts):
    actual = []
    for i in range(1, len(history)+1):
        r = re.fullmatch(f'  pair {i} · '+r'z (\S+) · r\+ (\S+), r− (\S+)'
                         r' · x\+ (\S+), x− (\S+) · difference (\S+)', next(lines))
        if not r:
            raise ValueError('missing actual endpoints')
        z, a, b, x, y, gap = map(F, r.groups())
        if gap != abs(x-y):
            raise ValueError('wrong step difference')
        actual.append((z, x, y, a, b))
        counts['assignments'] += 1
        counts['unequal'] += gap > 0
    changes = next(lines).removeprefix('  Signed changes · ')
    values = [] if changes == 'none' else list(map(F, changes.split()))
    if values != [b[0]-a[0] for a, b in zip(actual, actual[1:])]:
        raise ValueError('wrong movement')
    counts['transitions'] += len(values)
    counts['nonzero'] += sum(v != 0 for v in values)
    proof.validate(history, k, rho, d, m, p, actual)


def thresholds(lines, onset, size, counts):
    data = re.fullmatch(r'History Δ (\S+) · target Δ (\S+)', next(lines))
    if not data or (cut(data[1]), cut(data[2])) != (onset['history'], onset['target']):
        raise ValueError('wrong history or target threshold', onset)
    row = next(lines).split(' · ')
    if not size:
        if row != ['First match', MISSING]:
            raise ValueError('missing signed link')
    else:
        if row[0] != 'First match':
            raise ValueError('missing match onset')
        for k, field in zip(COUNTS, row[1:], strict=True):
            key, value = field.split()
            if key != k or cut(value) != onset[k]:
                raise ValueError('order threshold', k, field, onset)
    counts['thresholds'] += 6 if size else 2


def summary(lines, stage, key, choice, size, record, counts):
    label, *data = next(lines).split(' | ')
    if parse(label) != span(stage):
        raise ValueError('wrong interval', label, stage)
    counts['intervals'] += 1
    if stage['state'] != 'possible' or not size:
        state = stage['state'] if stage['state'] != 'possible' else MISSING
        if data != [state]:
            raise ValueError('wrong status', stage, data)
        counts[state.replace(' ', '_')] += 1
        return
    local = [answer(stage['scenario'], j) for j in ids(stage['tiles'])]
    total = proof.paths.union(local)
    i = COUNTS.index(choice)
    hits = [bool(entries(key, bits)[i][0]) for bits in local if bits is not None]
    verdict = 'match throughout' if all(hits) else 'match at some settings' if any(hits) else 'separated'
    values = entries(key, total)
    cells = [f'{n}/{d}/{q}' for (n, d, _), q in zip(values, ids(record['attainable']), strict=True)]
    if data != [*cells, record['least'], verdict, record['local_costs'].replace(' ', ',')]:
        raise ValueError('wrong minimum or disjoint counts', stage, key, choice, data)
    take(lines, f'  All lists together · tile {record["joint_lists"] or "none"}'
                f' · all maxima together · tile {record["joint_maxima"] or "none"}')
    take(lines, f'  Full list tiles {tile_list(record["full_tiles"])}'
                f' · maximum tiles {tile_list(record["best_tiles"])}')
    take(lines, '  union order IDs '+values[i][2])
    counts['no_joint_list'] += not record['joint_lists']
    counts['no_joint_maxima'] += not record['joint_maxima']
    counts['mixed'] += not all(hits) and any(hits)


@cache
def projections(name, d, n=None, choice=None):
    count = len(archived()[name][0])
    graph = branches(name)
    if n is None:
        return proof.sections(graph, count, d)
    fits = []
    for i, r in enumerate(tiles(name), 1):
        bits = answer(name, i)
        if bits is not None and n in proof.raw.graph.unpack(bits, choice):
            spans = proof.sections(graph, count, d, box(r))
            if spans is not None:
                fits.append(spans)
    if fits:
        return tuple(proof.graph.merged(s for a in group for s in a)
                     for group in zip(*fits, strict=True))
    return None


def positions(data, actual, counts):
    if actual is None or not actual:
        if data != (['impossible'] if actual is None else ['no checks']):
            raise ValueError('wrong status for projections')
    else:
        for i, (text, wanted) in enumerate(zip(data, actual, strict=True), 1):
            index, item = text.split(' ', 1)
            if index != f'z{i}' or intervals(item) != list(wanted):
                raise ValueError('wrong marginal set', text, wanted)
            counts['positions'] += 1
    counts['supports'] += 1


def supports(lines, name, site, choice, d, counts):
    if not numbers(site):
        return
    start, value = next(lines).split(' = ')
    delta, end = value.split(' · ')
    if (start != f'Individual ranges for saved {choice} at Δ' or F(delta) != d
            or end != 'dependent across checks'):
        raise ValueError('wrong position label')
    for n in numbers(site):
        label, orders, *data = next(lines).split(' · ')
        if (label != f'  Geometry {n}'
                or ids(orders.removeprefix('orders ')) != geometry_ids(site['order_ids'], n)):
            raise ValueError('wrong order support', label, orders)
        positions(data, projections(name, d, n, choice), counts)


def example(lines, history, k, t, rho, d, r, key, site, choice, examples, counts):
    title, *data = next(lines).split(' | ')
    line = re.fullmatch(r'Tile (\d+) · m (\S+), p (\S+)', title)
    m, p = edges(r)
    if not line or (line[1], F(line[2]), F(line[3])) != (r['tile'], m, p):
        raise ValueError('wrong example', title, r)
    bits = proof.raw.truth(t, m, p)
    if bits is None:
        if data != ['impossible target']:
            raise ValueError('target status')
    elif not int(site['eligible_orders']):
        if data != [MISSING]:
            raise ValueError('missing link')
    else:
        values = entries(key, bits)
        order_ids = values[COUNTS.index(choice)][2]
        least = next((v for v, (n, _, _) in zip('0124', values, strict=True) if not n), 'fail')
        status = 'separated' if order_ids == 'none' else 'match'
        if data != [*(f'{n}/{j}' for n, j, _ in values), least, status]:
            raise ValueError('wrong local values', data, values)
        take(lines, '  saved order IDs '+order_ids)
        counts['orders'] += len(ids(order_ids)) if order_ids != 'none' else 0
    counts['tiles'] += 1
    if r['mode'] == 'ordered':
        assignments(lines, history, k, rho, d, m, p, counts)
        if bits is not None:
            text = next(lines).removeprefix('Possible true offsets in µm  ')
            if intervals(text) != possible_offsets(t.nu, m, p, t.direction, t.ell, t.eta):
                raise ValueError('wrong true offset ranges')
            counts['offsets'] += 1
            if examples:
                read_details(lines, key, choice, t, m, p, counts)


def reader(part, total):
    counts = Counter()
    by_map = {(interval(r), r['scope']): r for r in rows('by_map')}
    onsets = {(model(r), r['scope']): r for r in rows('onsets')}
    stages = group('ranges', model)
    bands = group('bands', sample)
    points = group('pieces', sample)
    summaries = {sample(r): r for r in rows('summary')}
    samples = group('summary', model)
    for index, (name, (history, k, t)) in enumerate(archived().items()):
        if index % total != part:
            continue
        rho = radius(name)
        h = tuple(map(arguments, history))
        items = samples[name, 'ordered']
        for item in items:
            d = F(item['change'])
            lines = iter(calibration(h, k, rho, d, controls=True, support=True))
            inputs(lines, name, history, k, None, None, counts)
            for mode in MODES:
                heading(lines, mode)
                key = name, mode, int(item['sample'])
                start = next(lines).removeprefix('  History Δ ')
                if cut(start) != onsets[(name, mode), '1']['history']:
                    raise ValueError('wrong calibration onset')
                regions = bands[key]
                at(lines, d, 'possible history' if regions else 'impossible history', regions)
                if regions:
                    text = re.fullmatch(r'  Example m (\S+), p (\S+)', next(lines))
                    if not text:
                        raise ValueError('no calibration example')
                    m, p = map(F, text.groups())
                    if not accepts(tuple(map(band, regions)), m, p):
                        raise ValueError('wrong calibration band')
                    if mode == 'ordered':
                        assignments(lines, history, k, rho, d, m, p, counts)
                if mode == 'ordered':
                    text = next(lines).removeprefix('  Individual ranges, dependent · ')
                    positions(text.split(' · '), projections(name, d), counts)
            if list(lines):
                raise ValueError('extra calibration rows')
            counts['calibrations'] += 1

        for site in rows('scopes'):
            key = scope(site)
            number = site['scope']
            size = int(site['eligible_orders'])
            problem, loc, measurement, horizontal = key
            overall = loc[0] == 'all'
            where = None if overall else (loc[0], F(loc[1]))
            examples = overall and problem == 'pairs'
            for j, choice in enumerate(COUNTS):
                # Check every fixed Δ in overall selections. Cycle through
                # the bounds in map-specific checks, always reading the entire sweep.
                subset = items if overall else (items[(int(number)+j) % len(items)],)
                for item in subset:
                    d = F(item['change'])
                    lines = iter(query(h, k, rho, Target(*t), d, controls=True, ids=True,
                        problem=problem, measurement=measurement, horizontal=horizontal,
                        site=where, choice=choice, limit=66 if examples else 0, support=True))
                    start = next(lines)
                    if (not start.startswith(f'{problem} · {measurement} · x {horizontal} · ')
                            or not start.endswith(f'eligible orders {size}')
                            or where and loc[0].title() not in start):
                        raise ValueError('wrong selection', start)
                    inputs(lines, name, history, k, t, choice, counts)
                    for mode in MODES:
                        heading(lines, mode)
                        thresholds(lines, onsets[(name, mode), number], size, counts)
                        take(lines, f'Δ range | none | lower | two | all | least | saved {choice} | local costs')
                        for r in stages[name, mode]:
                            summary(lines, r, key, choice, size, by_map.get((interval(r), number)), counts)
                        if mode == 'ordered':
                            supports(lines, name, site, choice, d, counts)
                        tag = name, mode, int(item['sample'])
                        at(lines, d, summaries[tag]['state'], bands[tag])
                        if points[tag]:
                            take(lines, f'Tile example | none | lower | two | all | least | saved {choice}')
                        for r in points[tag]:
                            example(lines, history, k, t, rho, d, r, key, site, choice, examples, counts)
                    if list(lines):
                        raise ValueError('extra rows')
                    counts['queries'] += 1
    return counts
