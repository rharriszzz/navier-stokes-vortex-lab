"""R423 full checks. Run points and reader separately under the replay limits."""
import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from functools import cache
from itertools import product
import re

from physics_first.ring_coupling import read
from physics_first.ring_intervals import branches, possible, saved
from physics_first.ring_intervals_query import condition, query
from physics_first.ring_intervals_regions import RULES, profile, separation
from tests import ring_intervals_cycles as proof
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import data, numbers, point, totals
from tests.test_ring_lag_archive import known


def sweep():
    """Check all 28 decisions at every lifted point, including diagonal and contacts.

    Pack the 28 decisions into bits. For each branch put the bit at the
    first b strictly above its lower threshold in every row a strictly
    below its upper threshold. Carry it to the right in the row.
    """
    states = proof.supports()[0]
    masks = proof.regions()[0]
    cases = list(product(geometry(), proof.OPTIONS))
    result = {code: sum(((masks[key] >> i) & 1) << j for j, key in enumerate(cases))
              for i, code in enumerate(states)}
    checked = positive = 0
    for x, z, grid, fixed, left, right in proof.sweep():
        h = 1/(2+x)
        size = len(grid)
        rows = [[0]*(size+1) for _ in grid]
        for k, (n, choice) in enumerate(cases):
            for path in branches(geometry()[n], 2*h, z*h)[choice]:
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
    if checked != 877113*28:
        raise ValueError('incomplete endpoint sweep', checked)
    print(checked, 'decisions including', positive, 'positive at all lifted points.', flush=True)


def points():
    """Construct and read both directions for all distinct cycle truth sets."""
    sweep()
    checked = matches = 0
    for x, z, u, v in proof.supports()[0].values():
        h = 1/(2+x)
        d, a, b, lag = p = 2*h, u*h, v*h, z*h
        code = proof.flags(x, z, u, v)
        if profile(*p) != code:
            raise ValueError('endpoint tests', p)
        for (n, pair), key in product(geometry().items(), proof.OPTIONS):
            item = possible(pair, *p, key)
            if bool(item) != (n in proof.expected()[code, key]):
                raise ValueError('cycle disagreement', p, n, key)
            checked += 1
            if item is None:
                continue
            matches += 1
            cells, first, second = item
            if (cells[0] == cells[1]) != (n in known()):
                raise ValueError('horizontal phase', n, item)
            for t in (first, second):
                if not (a <= t.shift <= b and abs(t.lag) <= lag and -h <= t.lag < h
                        and (t.facing+t.lag) % d == t.far):
                    raise ValueError('offset', t)
            for reverse in (False, True):
                records = []
                for draw, cell, t in zip((pair[:2], pair[2:]), cells, (first, second), strict=True):
                    i, j = reversed(draw) if reverse else draw
                    records.append(saved(read(i, j, d, cell, t), key))
                if records[0] != records[1]:
                    raise ValueError('retained answers', records)
    if (checked, matches) != (100744, 53563):
        raise ValueError('comparison inventory', checked, matches)
    print(f'{checked} calls, {matches} constructions checked in both directions.')


def counts(line):
    match = re.search(r'orders (\d+)    comparisons (\d+)    disjoint (\d+)$', line)
    if not match:
        raise ValueError('missing counts', line)
    return tuple(map(int, match.groups()))


def triple(row):
    return tuple(int(row[k]) for k in ('orders', 'comparisons', 'disjoint'))


@cache
def printed(rule, d):
    """Parse the actual expressions displayed in the no-bounds query."""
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
    tested = ranges = 0
    for x, z, u, v in proof.supports()[0].values():
        if not z:  # A separate global instruction suppresses every rule at ν = 0.
            continue
        h = 1/(2+x)
        lengths = {'a': u*h, 'b': v*h, 'ν': z*h, 'ν-a': (z-u)*h, 'b+ν': (v+z)*h}
        code = proof.flags(x, z, u, v)
        for choice, mode in product(proof.OPTIONS, ('position', 'combined')):
            yes = any(lo <= lengths['a'] and lengths['b'] <= hi
                      for lo, hi in separation(2*h, choice, mode))
            hits = proof.expected()[code, choice]
            conflict = bool(hits) if mode == 'position' else 1425 in hits
            if yes == conflict:
                raise ValueError('separation ranges', choice, mode, x, z, u, v)
            ranges += 1
        for (n, choice), rule in RULES.items():
            yes = any(all(lengths[key] > bound if op == '>' else lengths[key] < bound
                          for key, op, bound in terms) for terms in printed(rule, 2*h))
            if yes != (n in proof.expected()[code, choice]):
                raise ValueError('displayed condition', rule, x, z, u, v)
            tested += 1
    print(tested, 'printed conditions and', ranges, 'separation decisions checked.', flush=True)


def slice_checks(profiles):
    """Read the singleton and open labels. Check all cuts and two interior points per span."""
    tested = samples = 0
    for row, key, axis in product(profiles, proof.OPTIONS, range(3)):
        d, *values = point(row)
        a, b, v = values
        low, high = ((-d/2, b), (a, d/2), (F(0), d/2))[axis]
        w = 1-d
        left = {0, w, -w, -2*w, d-2*w, w+v, v-d+w}
        cuts = (left, {-t for t in left}, {w, 2*w, a-w, -b-w, d-w+a, d-w-b})[axis]
        need = {low, high} | {t for t in cuts if low < t < high}
        values[axis] = None
        lines = query(d, *values, choice=key)
        field = ('a', 'b', 'ν')[axis]
        last = low
        for i, line in enumerate(lines[4:]):
            prefix = line.split('    orders')[0]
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
                mask = proof.expected()[proof.label(d, *values), key]
                if counts(line) != triple(totals()[mask, 'position', 'hidden']):
                    raise ValueError('slice', line, d, values, key)
                samples += 1
        if need or last != high:
            raise ValueError('missing endpoint', need)
        tested += 1
    print(tested, 'slices checked at', samples, 'points.', flush=True)


def reader():
    groups = data('groups')
    sample = {numbers(r): r for r in data('results')}
    for g in groups:
        r = sample[numbers(g)]
        site = None if g['case'] == 'all' else (g['case'], g['width_mm'])
        lines = query(*point(r), r['choice'], g['horizontal'], g['problem'], g['measurement'],
                      site=site, limit=0)
        if not lines[0].endswith('eligible orders '+g['eligible_orders']):
            raise ValueError('eligible group', g)
        if g['status'] == 'no link':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', g)
        elif counts(lines[-1]) != triple(g):
            raise ValueError('group', g)
    print(len(groups), 'group selections checked.', flush=True)
    examples = data('examples')
    for r in examples:
        lines = query(*point(r), r['choice'])
        if counts(lines[3]) != triple(totals()[numbers(r), 'position', 'hidden']):
            raise ValueError('example counts', r)
        if numbers(r) and lines[6] != lines[8]:
            raise ValueError('example readings', r)
    print(len(examples), 'examples checked.', flush=True)
    profiles = data('profiles')
    sets = 0
    for r, h, mode in product(profiles, ('hidden', 'known'), ('position', 'combined')):
        lines = query(*point(r), 'compare', h, measurement=mode)
        for key, line in zip(proof.OPTIONS, lines[3:], strict=True):
            mask = proof.expected()[proof.label(*point(r)), key]
            if line.split()[0] != key or counts(line) != triple(totals()[mask, mode, h]):
                raise ValueError('comparison', key, line)
        sets += 1
    print(sets, 'four-choice comparisons checked.', flush=True)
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
