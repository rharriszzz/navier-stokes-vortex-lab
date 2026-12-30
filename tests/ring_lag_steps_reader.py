"""R432. Parse the reader at every saved choice in all 88 scopes of each history."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import re

from physics_first.ring_lag_steps_audit import Target
from physics_first.ring_lag_steps_query import pair, query
from tests import ring_lag_steps_oracle as direct
from tests.ring_lag_edges_reader import entries, parse
from tests.test_ring_alignment_archive import SCOPES
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_clearance_archive import directions
from tests.test_ring_components_archive import orders
from tests.test_ring_intervals_archive import answer, record
from tests.test_ring_lag_edges_archive import possible_offsets
from tests.test_ring_lag_plan_archive import COUNTS
from tests.test_ring_lag_steps_archive import COSTS, MODES, archived, edges, rows, zone

HEADINGS = ('Paired steps', 'Control · separate magnitudes', 'Control · separate tight edge bounds',
            'Control · closing all edge endpoints')


def read_zone(text):
    pair_text, _, relation = text.partition(' and ')
    if not pair_text.startswith('m '):
        raise ValueError('missing minus interval', text)
    a, b = pair_text[2:].split(', p ')
    return parse(a), parse(b), relation or 'free'


def step_arg(s):
    return pair(' '.join(map(str, (s.lo, s.hi, *s.forward, *s.backward))))


def take(lines, wanted):
    actual = next(lines)
    if actual != wanted:
        raise ValueError('unexpected line', actual, wanted)


def read(lines, key, k, t, r, counts, *, summary=False):
    header, *data = next(lines).split(' | ')
    if summary:
        if header != 'Union over possible edges':
            raise ValueError('missing union')
    elif read_zone(header) != zone(r):
        raise ValueError('wrong edges', header, r)
    answer = direct.truth(t, *edges(r))
    counts['lines'] += 1
    if answer is None:
        if data != ['impossible target']:
            raise ValueError('impossible target', data)
        counts['impossible_target'] += 1
        return None
    if not eligible(*key[:3]):
        if data != ['no signed circulation link']:
            raise ValueError('missing link', data)
        counts['missing'] += 1
        return None
    values = entries(key, answer)
    ids = values[COUNTS.index(k)][2]
    least = next((c for c, (n, _, _) in zip('0124', values, strict=True) if not n), 'fail')
    state = 'separated' if ids == 'none' else 'match'
    if data != [*(f'{n}/{j}' for n, j, _ in values), least, state]:
        raise ValueError('decisions', key, k, data, values)
    take(lines, '  saved order IDs '+ids)
    counts[state] += 1
    return state, least


def magnitudes(lines, steps, mode, m, p, counts):
    line = re.fullmatch(r'All four lists together at m (\S+), p (\S+) µm', next(lines))
    if not line or tuple(map(F, line.groups())) != (m, p):
        raise ValueError('wrong joint edges')
    for i, s in enumerate(steps, 1):
        expr = r'x (\S+)' if mode == 'paired' else r'x\+ (\S+), x− (\S+)'
        data = re.fullmatch(f'  pair {i} · '+expr+' µm', next(lines))
        if not data:
            raise ValueError('missing magnitude')
        x, y = F(data[1]), F(data[1 if mode == 'paired' else 2])
        if not (s.lo <= min(x, y) <= max(x, y) <= s.hi):
            raise ValueError('outside step bracket')
        for a, r in ((x, s.forward), (-y, s.backward)):
            if direct.distance(a, r.ell) > r.eta or direct.direction(a, m, p) != r.direction:
                raise ValueError('printed step', a, r)
        counts[mode+'_assignments'] += 1


def read_details(lines, key, choice, t, m, p, counts):
    """Re-read every printed example in the all-map selections using nearest marks."""
    answer_bits = direct.truth(t, m, p)
    ids = entries(key, answer_bits)[COUNTS.index(choice)][2]
    for i in ([] if ids == 'none' else ids.split()):
        item = orders()[int(i)]
        header = re.fullmatch(r'True offsets (\S+), (\S+) µm · circular errors (\S+), (\S+) µm',
                              next(lines))
        if not header:
            raise ValueError('missing true offsets', i)
        first, second, e, f = map(F, header.groups())
        take(lines, f"{item['case'].title()} {item['width_mm']} mm    order {i}")
        coords, saved, labels = [], [], []
        for expected_lag, error in ((first, e), (second, f)):
            data = re.fullmatch(r'  (\d+) → (\d+)    possible offsets in µm    x (\S+)'
                                r'    facing (\S+)    far (\S+)    s (\S+)    λ (\S+)', next(lines))
            if not data:
                raise ValueError('missing phases', i)
            labels.extend(map(int, data.groups()[:2]))
            x, u, v, s, lag = map(F, data.groups()[2:])
            if not (all(0 <= r < direct.D for r in (x, u, v)) and t.a <= s <= t.b
                    and abs(lag) <= t.nu and expected_lag == lag == (v-u+direct.H) % direct.D-direct.H
                    and direct.direction(lag, m, p) == t.direction
                    and direct.distance(lag, t.ell) == error <= t.eta):
                raise ValueError('wrong true assignment', i)
            coords.append((x, u, v, s))
            saved.append(next(lines))
        if tuple(labels) != tuple(directions(item)):
            raise ValueError('wrong order', i, labels)
        if key[3] == 'known' and coords[0][0] != coords[1][0]:
            raise ValueError('horizontal phase', i)
        n = int(item['geometry'])
        reverse = record(n, direct.D, coords, True)
        for data, back, line in zip(record(n, direct.D, coords), reverse, saved, strict=True):
            fields = answer(data['gaps'], choice)
            expected = (f"  recorded steps {data['steps']}    start {data['start']}"
                        + (f'    saved counts {fields}' if fields else ''))
            if (line != expected or back['steps'] != tuple(-v for v in data['steps'])
                    or back['start'] != data['end'] or back['end'] != data['start']
                    or fields != answer(back['gaps'], choice)):
                raise ValueError('printed marks or reversal', line, expected)
        if saved[0] != saved[1]:
            raise ValueError('unequal saved marks')
        if key[2] == 'combined':
            take(lines, '  common signed changes in mm²/s, rounded for display')
            links = [r for r in rows('circulation') if r['order'] == i]
            if len(links) != 2:
                raise ValueError('paired products')
            for r in links:
                a, b = map(float, (F(r['facing_mm2_s']), F(r['far_mm2_s'])))
                take(lines, f"    link {item['circulation_link']}    product {r['product']}"
                            f"    facing {a:.9g}    far {b:.9g}")
                counts['products'] += 1
        counts['examples'] += 1


def parse_result(lines, key, k, steps, t, mode, summary, bands, pieces, counts):
    if not bands:
        take(lines, 'impossible history')
        counts['impossible_history'] += 1
        return
    for r in bands:
        if read_zone(next(lines).strip()) != zone(r):
            raise ValueError('history zone')
    take(lines, f'After target | none | lower | two | all | least | saved {k}')
    costs, states = set(), set()
    for r in pieces:
        item = read(lines, key, k, t, r, counts)
        if item is not None:
            state, least = item
            costs.add(least)
            states.add(state)
    if not summary['profile']:
        return
    actual = read(lines, key, k, t, summary, counts, summary=True)
    if states:
        verdict = ('match at some feasible bands' if len(states) == 2 else
                   'match at every feasible band' if 'match' in states else
                   'separated at every feasible band')
        order = [c for c in COSTS if c in costs]
        if actual != ('match' if 'match' in states else 'separated', order[-1]):
            raise ValueError('summary status')
        take(lines, f'Saved {k} · {verdict} · least by band {", ".join(order)} · least throughout {order[-1]}')
        counts['mixed'] += len(states) == 2
        counts['least'] += 1
    if mode in ('bounds', 'closed'):
        take(lines, '  These edge bounds can include pairs outside the calibration.')
        return
    m, p = edges(summary)
    magnitudes(lines, steps, mode, m, p, counts)
    if mode == 'paired':
        take(lines, 'At this band for the target')
        prefix = 'Possible true offsets in µm  '
        line = next(lines)
        if not line.startswith(prefix):
            raise ValueError('missing true offsets')
        wanted = possible_offsets(t.nu, m, p, t.direction, t.ell, t.eta)
        if [parse(v) for v in line[len(prefix):].split(' ∪ ')] != wanted:
            raise ValueError('true offsets at joint edges', line, wanted)
        counts['offsets'] += 1
        if key[1][0] == 'all':
            read_details(lines, key, k, t, m, p, counts)


def reader():
    counts = Counter()
    bands, pieces = defaultdict(list), defaultdict(list)
    for label, dst in (('bands', bands), ('pieces', pieces)):
        for r in rows(label):
            dst[r['scenario'], r['mode']].append(r)
    totals = {(r['scenario'], r['mode']): r for r in rows('summary')}
    for name, (steps, t) in archived().items():
        args = tuple(map(step_arg, steps)), Target(*t)
        for key, k in product(SCOPES, COUNTS):
            problem, site, measurement, horizontal = key
            where = None if site[0] == 'all' else (site[0], F(site[1]))
            result = query(*args, controls=True, choice=k, measurement=measurement, problem=problem,
                           horizontal=horizontal, site=where, limit=66 if where is None else 0, ids=True)
            if not result[0].endswith(f'eligible orders {len(eligible(*key[:3]))}'):
                raise ValueError('eligibility', result[0], key)
            lines = iter(result[result.index(HEADINGS[0]):])
            for mode, heading in zip(MODES, HEADINGS, strict=True):
                take(lines, heading)
                ref = name, mode
                parse_result(lines, key, k, steps, t, mode, totals[ref], bands[ref], pieces[ref], counts)
                counts[mode] += 1
            if next(lines, None) is not None:
                raise ValueError('extra text')
            counts['queries'] += 1
    print(dict(counts))
