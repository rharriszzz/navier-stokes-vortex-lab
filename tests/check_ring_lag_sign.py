"""R424 detailed verification. Run points and reader as separate bounded commands."""
import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from functools import cache
from itertools import product

from physics_first.ring_hidden import PATTERNS
from physics_first.ring_lag_sign_query import condition, query
from physics_first.ring_lag_sign_regions import RULES, profile, separation
from physics_first.ring_lag_sign import branches, possible
from tests import ring_lag_sign_cycles as proof
from tests import test_ring_signs_archive as earlier
from tests.check_ring_intervals import counts, triple
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import answer, numbers, point, record
from tests.test_ring_lag_sign_archive import data, totals
from tests.test_ring_lag_archive import known


def sweep():
    """Compare the open shift intervals with the cycle proof on every lifted tuple.

    Each branch contributes to the grid rows strictly below its a threshold.
    Turn on its bit in the first eligible b column and carry it rightwards.
    """
    states = proof.old.supports()[0]
    regions = proof.regions()[0]
    cases = list(product(geometry(), proof.COUNTS, proof.ANSWERS))
    result = {code: sum(((regions[k] >> i) & 1) << j for j, k in enumerate(cases))
              for i, code in enumerate(states)}
    checked = positive = 0
    for x, z, grid, fixed, left, right in proof.old.sweep():
        h = 1/(2+x)
        rows = [[0]*(len(grid)+1) for _ in grid]
        for k, (n, choice, sign) in enumerate(cases):
            for path in branches(geometry()[n], 2*h, z*h, sign)[choice]:
                start = bisect_right(grid, path.min_b/h)
                stop = bisect_left(grid, path.max_a/h)
                for i in range(stop):
                    rows[i][start] |= 1 << k
        for i, row in enumerate(rows):
            bits = 0
            for j, added in enumerate(row[:-1]):
                bits |= added
                if i <= j:
                    if bits != result[fixed | left[i] | right[j]]:
                        raise ValueError('constructor disagrees with cycles', x, z, grid[i], grid[j])
                    checked += len(cases)
                    positive += bits.bit_count()
    if checked != 877113*140:
        raise ValueError('incomplete endpoint sweep', checked)
    print(checked, 'decisions including', positive, 'positive at all lifted points.', flush=True)


def points():
    """Read all positive calls from absolute marks, independently in each direction."""
    sweep()
    expected = proof.expected()
    calls = checked = 0
    for x, z, u, v in proof.old.supports()[0].values():
        h = 1/(2+x)
        d, a, b, lag = p = (2*h, u*h, v*h, z*h)
        code = proof.flags(x, z, u, v)
        if profile(*p) != code:
            raise ValueError('endpoint flags', p)
        for (n, pair), choice, sign in product(geometry().items(), proof.COUNTS, proof.ANSWERS):
            item = possible(pair, *p, choice, lag_sign=sign)
            calls += 1
            if bool(item) != (n in expected[code, choice, sign]):
                raise ValueError('cycle decision', p, n, choice, sign)
            if not item:
                continue
            checked += 1
            cells, first, second = item
            phases = []
            answers = []
            for cell, layout in zip(cells, (first, second), strict=True):
                face, far, s, value = layout
                if not (a <= s <= b and abs(value) <= lag and -h <= value < h
                        and 0 <= face < d and 0 <= far < d and (face+value) % d == far):
                    raise ValueError('calibration', p, item)
                phases.append((PATTERNS[cell].sample(d), face, far, s))
                answers.append('negative' if value < 0 else 'positive' if value > 0 else 'zero')
            if sign != 'hidden' and (answers[0] != answers[1] or sign not in ('reported', answers[0])):
                raise ValueError('different answers', sign, item)
            if (phases[0][0] == phases[1][0]) != (n in known()):
                raise ValueError('horizontal alignment', n, item)
            for reverse in (False, True):
                marks = [(r['steps'], r['start'], answer(r['gaps'], choice))
                         for r in record(n, d, phases, reverse)]
                if marks[0] != marks[1]:
                    raise ValueError('absolute marks', marks, p, item)
    if (calls, checked) != (503720, 182956):
        raise ValueError('construction inventory', calls, checked)
    print(f'{calls} calls, {checked} positive constructions read in both directions.')


def symmetric():
    """Check all R421 cases for both starts over the full symmetric projection.

    The R421 cuts are in the new sweep on (u,v) = (−y,y), (−y,0)
    or (0,y). The grid is symmetric. Each closed half gives the same
    feasibility as the union over intervals confined to that strict sign.
    """
    states = set()
    count = 0
    for x, z, grid, *_ in proof.old.sweep():
        if grid != [-t for t in reversed(grid)]:
            raise ValueError('missing reflected cuts')
        for y in grid:
            if y < 0:
                continue
            codes = tuple(proof.flags(x, z, a, b) for a, b in ((-y, y), (-y, 0), (0, y), (0, 0)))
            states.add((earlier.flags(x, y, z), *codes))
            count += 1
    prior = earlier.expected()
    records = proof.expected()
    for old, whole, neg, pos, zero in states:
        for key, lag_sign in product(('none', 'all'), proof.ANSWERS):
            groups = {s: records[c, key, lag_sign] for s, c in
                      (('hidden', whole), ('negative', neg), ('positive', pos), ('zero', zero))}
            groups['reported'] = tuple(sorted(set(groups['negative']+groups['positive']+groups['zero'])))
            for sx, answer_set in groups.items():
                if prior['both', key == 'all', sx, lag_sign, old] != answer_set:
                    raise ValueError('R421 control', sx, lag_sign, key, old)
    print(count, 'symmetric points and', len(states)*50, 'distinct control checks.', flush=True)


@cache
def printed(rule, d):
    text = condition(rule, d)
    if not text:
        return ()
    clauses = []
    for expr in text.split(' or '):
        terms = []
        for term in expr.split(' and '):
            name, op, bound = term.split()
            if op not in ('>', '<'):
                raise ValueError('comparator', term)
            terms.append((name, op, F(bound)))
        clauses.append(terms)
    return clauses


def check_printed_rules():
    """Substitute numeric lengths in the printed conditions, including strict ties."""
    tested = ranges = 0
    sets = (set(geometry()), known(), {1425})
    for x, z, u, v in proof.old.supports()[0].values():
        h = 1/(2+x)
        values = {'a': u*h, 'b': v*h, 'ν': z*h, 'ν-a': (z-u)*h, 'b+ν': (v+z)*h}
        code = proof.flags(x, z, u, v)
        for key, sy in product(proof.COUNTS, proof.ANSWERS):
            mask = proof.expected()[code, key, sy]
            for eligible in sets:
                spans = separation(2*h, z*h, eligible, key, sy)
                if any(a <= values['a'] and values['b'] <= b for a, b in spans) == bool(
                        eligible.intersection(mask)):
                    raise ValueError('separation ranges', key, sy, x, z, u, v)
                if not spans or not all(-h <= a <= b <= h for a, b in spans):
                    raise ValueError('invalid range endpoints')
                if any(not (a < c and b < d) for (a, b), (c, d) in zip(spans, spans[1:])):
                    raise ValueError('nonmaximal ranges')
                ranges += 1
        if z:
            for (n, key, sy), rule in RULES.items():
                yes = any(all(values[k] > t if op == '>' else values[k] < t
                              for k, op, t in clause) for clause in printed(rule, 2*h))
                if yes != (n in proof.expected()[code, key, sy]):
                    raise ValueError('displayed condition', rule, x, z, u, v)
                tested += 1
    print(tested, 'printed conditions and', ranges, 'closed range decisions checked.', flush=True)


def slice_checks(profiles):
    """Read every singleton and open piece, testing two interior points on each open piece."""
    tested = samples = impossible = 0
    for row, key, sy, axis in product(profiles, proof.COUNTS, proof.ANSWERS, range(3)):
        d, *values = point(row)
        a, b, v = values
        low, high = ((-d/2, b), (a, d/2), (F(0), d/2))[axis]
        w = 1-d
        left = {0, w, -w, -2*w, d-2*w, w+v, v-d+w, v-w, v}
        cuts = (left, {-t for t in left}, {w, 2*w, a-w, -b-w, d-w+a, d-w-b, a+w, w-b, a, -b})[axis]
        need = {low, high} | {t for t in cuts if low < t < high}
        values[axis] = None
        lines = query(d, *values, choice=key, lag_sign=sy)
        restricted = sy in ('negative', 'positive')
        if restricted and values[2] == 0:
            if not lines[-1].startswith('This answer is impossible'):
                raise ValueError('named sign on zero allowance')
            impossible += 1
            continue
        field = ('a', 'b', 'ν')[axis]
        last = low
        for i, line in enumerate(lines[4:]):
            prefix = line.split('    ')[0]
            if not prefix.startswith(field+' '):
                raise ValueError('wrong free variable', line)
            label = prefix[2:]
            if i % 2 == 0:
                if label != '{'+str(last)+'}':
                    raise ValueError('missing contact', line, last)
                need.remove(last)
                points = (last,)
            else:
                if not (label.startswith('(') and label.endswith(')')):
                    raise ValueError('open interval', line)
                start, end = map(F, label[1:-1].split(', '))
                if not start == last < end <= high:
                    raise ValueError('noncontiguous', line)
                last = end
                points = ((2*start+end)/3, (start+2*end)/3)
            for t in points:
                values[axis] = t
                if restricted and not values[2]:
                    if line != 'ν {0}    impossible with this sign':
                        raise ValueError('zero allowance', line)
                else:
                    mask = proof.expected()[proof.label(d, *values), key, sy]
                    if counts(line) != triple(totals()[mask, 'position', 'hidden']):
                        raise ValueError('slice', line, d, values, key, sy)
                samples += 1
        if need or last != high:
            raise ValueError('missing endpoint', need)
        tested += 1
    print(tested, 'slices checked at', samples, 'points and', impossible,
          'impossible sign requests.', flush=True)


def reader():
    groups = data('groups')
    sample = {numbers(r): r for r in data('results') if F(r['lag'])}
    for g in groups:
        r = sample[numbers(g)]
        site = None if g['case'] == 'all' else (g['case'], g['width_mm'])
        lines = query(*point(r), r['choice'], r['lag_sign'], g['horizontal'], g['problem'],
                      g['measurement'], site=site, limit=0)
        if not lines[0].endswith('eligible orders '+g['eligible_orders']):
            raise ValueError('eligible group', g)
        if g['status'] == 'no link':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', g)
        elif counts(lines[-1]) != triple(g):
            raise ValueError('group', g)
    print(len(groups), 'group selections checked.', flush=True)
    for r in data('examples'):
        sy = r['lag_sign']
        lines = query(*point(r), r['choice'], sy)
        if not F(r['lag']) and sy in ('positive', 'negative'):
            if not lines[-1].startswith('This answer is impossible'):
                raise ValueError('infeasible sign in example')
        elif counts(lines[3]) != triple(totals()[numbers(r), 'position', 'hidden']):
            raise ValueError('example counts', r)
        marks = [line for line in lines if 'recorded steps' in line]
        if numbers(r) and (len(marks) != 2 or marks[0] != marks[1]):
            raise ValueError('example readings', r)
    print(len(data('examples')), 'examples checked.', flush=True)
    profiles = data('profiles')
    sets = 0
    for r, h, mode in product(profiles, ('hidden', 'known'), ('position', 'combined')):
        lines = query(*point(r), 'compare', horizontal=h, measurement=mode)
        code = proof.label(*point(r))
        for line in lines[7:-1]:
            sy, *details = line.split()
            if not F(r['lag']) and sy in ('negative', 'positive'):
                if 'impossible' not in details:
                    raise ValueError('invalid sign', line)
                continue
            cells = []
            for key in proof.COUNTS:
                mask = proof.expected()[code, key, sy]
                _, count, disjoint = triple(totals()[mask, mode, h])
                cells.append(f'{count}/{disjoint}')
            least = next((n for n, t in zip(('0', '1', '2', '4'), cells, strict=True)
                          if t == '0/0'), 'fail')
            if details != [*cells, least]:
                raise ValueError('comparison', line, r)
        if {s.split()[0] for s in lines[7:-1]} != set(proof.ANSWERS):
            raise ValueError('missing sign')
        sets += 1
    print(sets, 'comparison tables checked.', flush=True)
    symmetric()
    slice_checks(profiles)
    check_printed_rules()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('points', 'reader'))
    args = parser.parse_args()
    if args.mode == 'points':
        points()
    else:
        reader()
