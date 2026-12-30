"""R433. Re-read printed thresholds, costs, orders, evidence and both controls."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
import re

from physics_first.ring_lag_mismatch_query import calibration, query
from physics_first.ring_lag_steps_audit import Target
from tests import ring_lag_mismatch_oracle as proof
from tests.ring_lag_edges_reader import entries, parse
from tests.ring_lag_steps_reader import read_details, step_arg, take
from tests.test_ring_lag_edges_archive import possible_offsets
from tests.test_ring_lag_mismatch_archive import (
    COSTS, COUNTS, archived, box, condition, edges, firsts, group, ids, rows, sample, scope, span, zone,
)

HEADINGS = ('Calibrated bands', 'Control · tight edge ranges', 'Control · closing the ranges')
MISSING = 'no signed circulation link'
raw = proof.raw


def cut(text):
    if text == 'never':
        return text
    if text[0] not in '≥>':
        raise ValueError('expected threshold', text)
    return ('>=' if text[0] == '≥' else '>')+str(F(text[1:]))


def read_zone(line, k):
    region, *flags = line.strip().split(' and ')
    if not region.startswith('m '):
        raise ValueError('missing region', line)
    m, p = region[2:].split(', p ')
    mp, pm = 'm−p < κ', 'p−m < κ'
    if flags != [f for f in (mp, pm) if f in flags]:
        raise ValueError('wrong diagonal', flags)
    return parse(m), parse(p), k, mp in flags, pm in flags


def read_steps(lines, steps, k, label, counts):
    line = re.fullmatch(label+r' at m (\S+), p (\S+)', next(lines))
    if not line:
        raise ValueError('missing edges')
    m, p = map(F, line.groups())
    steps_found = []
    for i, _ in enumerate(steps, 1):
        data = re.fullmatch(f'  pair {i} · '+r'x\+ (\S+), x− (\S+) · difference (\S+)', next(lines))
        if not data:
            raise ValueError('missing pair')
        x, y, gap = map(F, data.groups())
        if abs(x-y) != gap:
            raise ValueError('wrong displacement difference')
        steps_found.append((x, y))
        counts['assignments'] += 1
        counts['unequal'] += gap > 0
    proof.validate(steps, m, p, k, steps_found)
    return m, p


def intersect(x, y):
    lo = max(x[0], y[0])
    hi = min(x[1], y[1])
    if hi < lo or hi == lo and not (raw.inside(x, lo) and raw.inside(y, lo)):
        return None
    return lo, hi, raw.inside(x, lo) and raw.inside(y, lo), raw.inside(x, hi) and raw.inside(y, hi)


def cases():
    """Build independent expected controls from the validated projections and tiles."""
    tiles = group('tiles', lambda r: r['scenario'])
    bands, pieces = group('bands', sample), group('pieces', sample)
    for r in rows('summary'):
        ref, k = sample(r), F(r['kappa'])
        name = r['scenario']
        _, t = archived()[name]
        areas = [zone(b, k) for b in bands[ref]]
        records = [(zone(p, k), raw.truth(t, *edges(p))) for p in pieces[ref]]
        variants = [(areas, records)]
        if areas:
            for close in (False, True):
                hull = []
                for i in (0, 1):
                    lo, hi = min(z[i][0] for z in areas), max(z[i][1] for z in areas)
                    hull.append((lo, hi, close or any(raw.inside(z[i], lo) for z in areas),
                                 close or any(raw.inside(z[i], hi) for z in areas)))
                clipped = []
                for tile in tiles[name]:
                    x, y = (intersect(a, b) for a, b in zip(hull, box(tile), strict=True))
                    if x and y:
                        bits = raw.truth(t, proof.mid(x), proof.mid(y))
                        clipped.append(((x, y, k, False, False), bits))
                variants.append(([(*hull, k, False, False)], clipped))
        yield name, r, k, variants


@cache
def least(key, bits):
    return next((c for c, (n, _, _) in zip('0124', entries(key, bits), strict=True) if not n), 'fail')


def decision(key, choice, size, answers, summary):
    """Return the expected printed fields, saved IDs and all four actual ID lists."""
    if not answers:
        return ('impossible history',), None, ()
    union = proof.union(answers)
    if union is None:
        return ('impossible target',), None, ()
    if not size:
        return (MISSING,), None, ()
    scores = entries(key, union)
    index = COUNTS.index(choice)
    lists = tuple(item[2] for item in scores)
    fields = [*(f'{n}/{d}' for n, d, _ in scores), least(key, union)]
    if summary:
        possible = [b for b in answers if b is not None]
        verdicts = {bool(entries(key, b)[index][0]) for b in possible}
        fields.append('match at some bands' if len(verdicts) == 2 else
                      'match at every band' if True in verdicts else 'separated')
        costs = {least(key, b) for b in possible}
        fields.append(','.join(c for c in COSTS if c in costs))
    else:
        fields.append('match' if scores[index][0] else 'separated')
    return tuple(fields), lists[index], lists


def read_value(lines, expected, counts):
    fields, saved, _ = expected
    label, *data = next(lines).split(' | ')
    if tuple(data) != fields:
        raise ValueError('wrong costs or verdict', data, fields)
    counts['lines'] += 1
    if saved is not None:
        take(lines, '  saved order IDs '+saved)
        counts['orders'] += len(ids(saved)) if saved != 'none' else 0
        counts['matches'] += saved != 'none'
        counts['mixed'] += 'match at some bands' in data
    else:
        counts['missing'] += fields[0] == MISSING
        counts['impossible_history'] += fields[0] == 'impossible history'
        counts['impossible_target'] += fields[0] == 'impossible target'
    return label


def timeline(name, intervals, key, choice, size):
    """Coalesce on all four lists and the local answers, not on totals alone."""
    result = []
    for r in intervals:
        s = span(r)
        values = proof.possible(firsts(name), proof.mid(s))
        expected = decision(key, choice, size, values, True)
        if result and result[-1][1] == expected:
            old, _ = result.pop()
            s = old[0], s[1], old[2], s[3]
        result.append((s, expected))
    return result


def header(lines, steps, t, counts):
    take(lines, 'κ bounds |x+ − x−| in every pair · all distances in µm')
    for i, s in enumerate(steps, 1):
        r = re.fullmatch(f'Pair {i} · '+r'\[(\S+), (\S+)\] · \+ (\w+) (\S+) ± (\S+)'
                         r' · − (\w+) (\S+) ± (\S+)', next(lines))
        if not r or s != (F(r[1]), F(r[2]), (r[3], F(r[4]), F(r[5])), (r[6], F(r[7]), F(r[8]))):
            raise ValueError('wrong step', i, s)
    if t:
        r = re.fullmatch(r'Target · s in \[(\S+), (\S+)\] · \|λ\| ≤ (\S+) · (\w+) · ℓ (\S+) · η (\S+)',
                         next(lines))
        if not r or t != (F(r[1]), F(r[2]), F(r[3]), r[4], F(r[5]), F(r[6])):
            raise ValueError('wrong target')
        if not next(lines).startswith('Both starts and four movements · saved '):
            raise ValueError('missing choice')
    counts['headers'] += 1


def thresholds(lines, onset, size, counts):
    line = re.fullmatch(r'History (\S+) · target (\S+)', next(lines))
    if not line or (cut(line[1]), cut(line[2])) != (onset['history'], onset['target']):
        raise ValueError('history or target onset', onset)
    row = next(lines).split(' · ')
    if not size:
        if row != ['First match', MISSING]:
            raise ValueError('missing link')
    else:
        if row[0] != 'First match':
            raise ValueError('order onsets')
        for c, data in zip(COUNTS, row[1:], strict=True):
            k, first = data.split()
            if k != c or cut(first) != onset[c]:
                raise ValueError('first match', c, first, onset)
        counts['thresholds'] += 4
    counts['thresholds'] += 2


def read_zones(lines, regions, k):
    if not regions:
        take(lines, 'impossible history')
    for z in regions:
        if read_zone(next(lines), k) != z:
            raise ValueError('wrong history', z)


def fixed(lines, summary, k, variants, key, choice, size, steps, t, title, counts):
    if F(next(lines).removeprefix('At κ = ')) != k:
        raise ValueError('wrong bound')
    for i, (regions, pieces) in enumerate(variants):
        take(lines, HEADINGS[i])
        read_zones(lines, regions, k)
        if not regions:
            break
        counts['controls'] += i != 0
        take(lines, 'After target | none | lower | two | all | least | saved '+choice)
        answers = set()
        for z, bits in pieces:
            answers.add(bits)
            expect = decision(key, choice, size, {bits}, False)
            if read_zone(read_value(lines, expect, counts), k) != z:
                raise ValueError('wrong edges', z)
        if answers == {None}:
            if i == 0:
                read_steps(lines, steps, k, 'History alone', counts)
            continue
        take(lines, 'Across feasible bands | '+title)
        expect = decision(key, choice, size, answers, True)
        if read_value(lines, expect, counts) != 'Union':
            raise ValueError('missing summary')
        if i:
            take(lines, '  These ranges can include bands outside the history.')
            continue
        m, p = read_steps(lines, steps, k, 'All four lists together', counts)
        if (m, p) != edges(summary) or raw.truth(t, m, p) != proof.union(answers):
            raise ValueError('wrong joint assignment')
        prefix = 'Possible true offsets in µm  '
        line = next(lines)
        if not line.startswith(prefix):
            raise ValueError('missing true offsets')
        wanted = possible_offsets(t.nu, m, p, t.direction, t.ell, t.eta)
        if [parse(v) for v in line[len(prefix):].split(' ∪ ')] != wanted:
            raise ValueError('wrong true offsets')
        counts['offsets'] += 1
        if key[1][0] == 'all':
            read_details(lines, key, choice, t, m, p, counts)


def reader():
    counts = Counter()
    tests = {name: [] for name in archived()}
    for name, r, k, variants in cases():
        steps, _ = archived()[name]
        args = tuple(map(step_arg, steps))
        tests[name].append((r, k, variants))
        lines = iter(calibration(args, k, controls=True))
        header(lines, steps, None, counts)
        if cut(next(lines).removeprefix('History ')) != condition(proof.onset(steps)):
            raise ValueError('history threshold')
        if F(next(lines).removeprefix('At κ = ')) != k:
            raise ValueError('wrong bound')
        for i, (regions, _) in enumerate(variants):
            take(lines, HEADINGS[i])
            read_zones(lines, regions, k)
            if i == 0 and regions:
                read_steps(lines, steps, k, 'One history', counts)
        if next(lines, None) is not None:
            raise ValueError('extra calibration text')
        counts['calibrations'] += 1
    starts = {(r['scenario'], r['scope']): r for r in rows('onsets')}
    ranges = group('ranges', lambda r: r['scenario'])
    for name, (steps, t) in archived().items():
        args = tuple(map(step_arg, steps)), Target(*t)
        for i, (site, choice) in enumerate(product(rows('scopes'), COUNTS)):
            key = scope(site)
            size = int(site['eligible_orders'])
            problem, location, measurement, horizontal = key
            where = None if location[0] == 'all' else (location[0], F(location[1]))
            summary, k, variants = tests[name][i % len(tests[name])]
            result = query(*args, k, controls=True, choice=choice, measurement=measurement, problem=problem,
                           horizontal=horizontal, site=where, limit=66 if where is None else 0, ids=True)
            lines = iter(result)
            if not next(lines).endswith('eligible orders '+str(size)):
                raise ValueError('eligibility', key)
            header(lines, steps, t, counts)
            thresholds(lines, starts[name, site['scope']], size, counts)
            for _ in range(3):
                next(lines)
            title = f'none | lower | two | all | least throughout | saved {choice} | costs by band'
            take(lines, 'κ range | '+title)
            for span_here, expected in timeline(name, ranges[name], key, choice, size):
                if parse(read_value(lines, expected, counts)) != span_here:
                    raise ValueError('wrong timeline', name, key)
                counts['intervals'] += 1
            fixed(lines, summary, k, variants, key, choice, size, steps, t, title, counts)
            if next(lines, None) is not None:
                raise ValueError('extra text')
            counts['queries'] += 1
    print(dict(counts))
