"""R434. Read the printed table and every actual example in all 88 selections."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
import re

from physics_first.ring_lag_zero_query import Target, calibration, pair, query
from tests import ring_lag_zero_oracle as proof
from tests.ring_lag_edges_reader import entries, parse
from tests.ring_lag_mismatch_reader import MISSING, cut
from tests.ring_lag_steps_reader import read_details, take
from tests.test_ring_lag_edges_archive import possible_offsets
from tests.test_ring_lag_zero_archive import (
    COUNTS, MODES, accepts, answer, archived, band, edges, group, ids, interval, model, numbers,
    rows, sample, scope, span,
)

HEADINGS = ('One shared zero', 'Control · one zero per pair',
            'Control · tight edge intervals', 'Control · closed edge intervals')
TERMS = {'m': (1, 0), 'p': (2, 0), 'm+p': (1, 2), 'm−p': (1, -2)}
CHOICES = ('no reference counts', 'lower facing', 'lower facing and upper far',
           'lower and upper on each side')


def arguments(obs):
    s, plus, minus = obs
    return pair(' '.join(map(str, (s.lo, s.hi, *s.forward, *s.backward, *plus, *minus))))


def header(lines, history, k, t, choice, counts):
    text = re.fullmatch(r'κ = (\S+) · \|x\+ − x−\| ≤ κ, \|z\| ≤ ρ · all distances in µm', next(lines))
    if not text or F(text[1]) != k:
        raise ValueError('cap')
    for i, (s, plus, minus) in enumerate(history, 1):
        r = re.fullmatch(f'Pair {i} · '+r'\[(\S+), (\S+)\] · \+ (\w+) (\S+) ± (\S+)'
                         r' · − (\w+) (\S+) ± (\S+)', next(lines))
        if not r or s != (F(r[1]), F(r[2]), (r[3], F(r[4]), F(r[5])), (r[6], F(r[7]), F(r[8]))):
            raise ValueError('wrong step', i, s)
        r = re.fullmatch(r'  r\+ \[(\S+), (\S+)\], r− \[(\S+), (\S+)\]', next(lines))
        if not r or (*plus, *minus) != tuple(map(F, r.groups())):
            raise ValueError('wrong endpoints', i, plus, minus)
    if t:
        r = re.fullmatch(r'Target · s in \[(\S+), (\S+)\] · \|λ\| ≤ (\S+) · (\w+) · ℓ (\S+) · η (\S+)',
                         next(lines))
        if not r or t != (F(r[1]), F(r[2]), F(r[3]), r[4], F(r[5]), F(r[6])):
            raise ValueError('wrong target')
        take(lines, 'Both starts and four movements · saved '+CHOICES[COUNTS.index(choice)])
        for text in ('Each cell gives', 'Least covers', 'Lower saves'):
            if not next(lines).startswith(text):
                raise ValueError('missing guide')
    counts['headers'] += 1


def intervals(text):
    return [] if text == 'empty' else [parse(q) for q in text.split(' ∪ ')]


def heading(lines, name, mode, sets):
    take(lines, HEADINGS[MODES.index(mode)])
    if mode == 'shared':
        start, data = next(lines).split(' · ')
        if (start != '  History z before applying ρ'
                or intervals(data) != [span(q) for q in sets[name, 'history', '', '']]):
            raise ValueError('wrong history zero set')
    if mode in ('tight', 'closed'):
        take(lines, '  Independent edge intervals can include settings outside the history.')


def at(lines, rho, state, regions):
    line = re.fullmatch('At ρ = '+r'(\S+) · (.+)', next(lines))
    if not line or F(line[1]) != rho or line[2] != state:
        raise ValueError('wrong fixed radius or status')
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


def assignments(lines, history, k, rho, mode, m, p, counts):
    actual = []
    zero = None
    for i in range(1, len(history)+1):
        r = re.fullmatch(f'  pair {i} · '+r'z (\S+) · r\+ (\S+), r− (\S+)'
                         r' · x\+ (\S+), x− (\S+) · difference (\S+)', next(lines))
        if not r:
            raise ValueError('missing actual endpoints')
        z, a, b, x, y, gap = map(F, r.groups())
        if gap != abs(x-y):
            raise ValueError('wrong step difference')
        if mode == 'shared':
            zero = z
        actual.append((z, x, y, a, b))
        counts['assignments'] += 1
        counts['unequal'] += gap > 0
    if not history and mode == 'shared':
        zero = F(next(lines).removeprefix('  z '))
    proof.validate(history, k, rho, (m, p, zero, actual), mode == 'separate')
    return zero


def thresholds(lines, onset, size, counts):
    data = re.fullmatch(r'History ρ (\S+) · target ρ (\S+)', next(lines))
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


def tile_list(data):
    return ' '.join(v if v != '0' else '–' for v in data.split())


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
    total = proof.old.union(local)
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
def geometry_ids(order_ids, n):
    from tests.test_ring_components_archive import orders

    return [i for i in ids(order_ids) if int(orders()[i]['geometry']) == n]


def supports(lines, name, site, choice, sets, counts):
    if not numbers(site):
        return
    take(lines, 'Shared z for the saved choice before applying ρ')
    for n in numbers(site):
        label, data, orders = next(lines).split(' · ')
        if (label != f'  Geometry {n}' or ids(orders.removeprefix('orders ')) != geometry_ids(site['order_ids'], n)
                or intervals(data) != [span(r) for r in sets[name, 'match', str(n), choice]]):
            raise ValueError('wrong order support', label, data, orders)
        counts['zero_sets'] += 1


def example(lines, history, k, t, rho, r, key, site, choice, examples, counts):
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
    if r['mode'] in MODES[:2]:
        zero = assignments(lines, history, k, rho, r['mode'], m, p, counts)
        if zero != (F(r['zero']) if r['zero'] else None):
            raise ValueError('wrong shared zero')
        if bits is not None:
            text = next(lines).removeprefix('Possible true offsets in µm  ')
            if intervals(text) != possible_offsets(t.nu, m, p, t.direction, t.ell, t.eta):
                raise ValueError('wrong true offset ranges')
            counts['offsets'] += 1
            if examples:
                read_details(lines, key, choice, t, m, p, counts)


def reader():
    counts = Counter()
    sets = group('zeros', lambda r: (r['scenario'], r['kind'], r['geometry'], r['choice']))
    by_map = {(interval(r), r['scope']): r for r in rows('by_map')}
    onsets = {(model(r), r['scope']): r for r in rows('onsets')}
    stages = group('ranges', model)
    bands = group('bands', sample)
    points = group('pieces', sample)
    summaries = {sample(r): r for r in rows('summary')}
    samples = group('summary', model)
    for name, (history, k, t) in archived().items():
        h = tuple(map(arguments, history))
        items = samples[name, 'shared']
        for item in items:
            rho = F(item['rho'])
            lines = iter(calibration(h, k, rho, controls=True))
            header(lines, history, k, None, None, counts)
            for mode in MODES:
                heading(lines, name, mode, sets)
                key = name, mode, int(item['sample'])
                start = next(lines).removeprefix('  History ρ ')
                if cut(start) != onsets[(name, mode), '1']['history']:
                    raise ValueError('wrong calibration onset')
                regions = bands[key]
                at(lines, rho, 'possible history' if regions else 'impossible history', regions)
                if regions:
                    text = re.fullmatch(r'  Example m (\S+), p (\S+)', next(lines))
                    if not text:
                        raise ValueError('no calibration example')
                    m, p = map(F, text.groups())
                    if not accepts(tuple(map(band, regions)), m, p):
                        raise ValueError('wrong calibration band')
                    if mode in MODES[:2]:
                        assignments(lines, history, k, rho, mode, m, p, counts)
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
                # Check every fixed radius in overall selections. Cycle through
                # the radii in map-specific checks, always reading the entire sweep.
                subset = items if overall else (items[(int(number)+j) % len(items)],)
                for item in subset:
                    rho = F(item['rho'])
                    lines = iter(query(h, k, Target(*t), rho, controls=True, ids=True,
                        problem=problem, measurement=measurement, horizontal=horizontal,
                        site=where, choice=choice, limit=66 if examples else 0, support=True))
                    start = next(lines)
                    if (not start.startswith(f'{problem} · {measurement} · x {horizontal} · ')
                            or not start.endswith(f'eligible orders {size}')
                            or where and loc[0].title() not in start):
                        raise ValueError('wrong selection', start)
                    header(lines, history, k, t, choice, counts)
                    for mode in MODES:
                        heading(lines, name, mode, sets)
                        thresholds(lines, onsets[(name, mode), number], size, counts)
                        take(lines, f'ρ range | none | lower | two | all | least | saved {choice} | local costs')
                        for r in stages[name, mode]:
                            summary(lines, r, key, choice, size, by_map.get((interval(r), number)), counts)
                        if mode == 'shared':
                            supports(lines, name, site, choice, sets, counts)
                        tag = name, mode, int(item['sample'])
                        at(lines, rho, summaries[tag]['state'], bands[tag])
                        if points[tag]:
                            take(lines, f'Tile example | none | lower | two | all | least | saved {choice}')
                        for r in points[tag]:
                            example(lines, history, k, t, rho, r, key, site, choice, examples, counts)
                    if list(lines):
                        raise ValueError('extra rows')
                    counts['queries'] += 1
    return counts
