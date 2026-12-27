"""R422 detailed checks. Run points and reader separately under the replay limits."""
import argparse
from fractions import Fraction as F
from functools import cache
from itertools import product
import re

from physics_first.ring_coupling import read
from physics_first.ring_gaps import possible, saved
from physics_first.ring_gaps_query import condition, query
from physics_first.ring_gaps_regions import slice_at
from tests import ring_gaps_cycles as proof
from tests.test_ring_gain_archive import table
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_lag_archive import known


def points():
    """Compare the constructive solution with the graph on every cell and face."""
    results = proof.expected()
    checked = matches = 0
    for x, y, z in proof.graph.samples(proof.graph.forms()):
        h = 1/(2+x)
        d, r, v = 2*h, y*h, z*h
        code = proof.flags(x, y, z)
        for (n, pair), (f, b, sx) in product(geometry().items(), proof.OPTIONS):
            item = possible(pair, d, r, v, f, b, sx)
            if bool(item) != (n in results[f, b, sx, code]):
                raise ValueError('cycle disagreement', n, d, r, v, f, b, sx)
            checked += 1
            if item is None:
                continue
            matches += 1
            cells, a, other = item
            if (cells[0] == cells[1]) != (n in known()):
                raise ValueError('horizontal phase', n, item)
            for t in (a, other):
                if not (abs(t.shift) <= r and abs(t.lag) <= v and -h <= t.lag < h
                        and (t.facing+t.lag) % d == t.far):
                    raise ValueError('offset', t)
                if sx != 'reported' and (t.shift > 0)-(t.shift < 0) != proof.SIGNS[sx]:
                    raise ValueError('center sign', sx, t.shift)
            for reverse in (False, True):
                records = []
                for draw, cell, t in zip((pair[:2], pair[2:]), cells, (a, other), strict=True):
                    u, w = reversed(draw) if reverse else draw
                    records.append(saved(read(u, w, d, cell, t), t, f, b))
                if records[0] != records[1]:
                    raise ValueError('retained answers', records)
    if (checked, matches) != (1602300, 472454):
        raise ValueError('comparison inventory', checked, matches)
    print(f'{checked} comparisons, {matches} constructions checked in both directions.')


def point(row):
    return tuple(F(row[k]) for k in ('delta', 'radius', 'lag'))


def options(row):
    return {k: row[k] for k in ('facing', 'far', 'shift_sign')}


def counts(line):
    match = re.search(r'orders (\d+)    comparisons (\d+)$', line)
    if not match:
        raise ValueError('missing counts', line)
    return tuple(map(int, match.groups()))


@cache
def printed(rule, d):
    """Read the simplified inequalities emitted by the no-bounds query."""
    text = condition(rule, d)
    if text is None:
        return ()
    if text == 'for any positive bounds':
        return ((),)
    terms = []
    for term in text.removeprefix('if ').split(' or '):
        terms.append([(name, F(value)) for name, value in
                      (token.split(' > ') for token in term.split(' and '))])
    return terms


def check_printed_rules():
    """Test the human-readable conditions at all positive sweep points."""
    examples = {r['rule']: (int(r['geometry']), r['facing'], r['far'], r['shift_sign'])
                for r in table('rules', 422)}
    tested = 0
    for x, y, z in proof.graph.samples(proof.graph.forms()):
        if y == 0 or z == 0:
            continue
        h = 1/(2+x)
        lengths = {'ρ': y*h, 'ν': z*h, 'ρ + ν': (y+z)*h}
        for rule, (n, f, b, sx) in examples.items():
            yes = any(all(lengths[key] > bound for key, bound in term) for term in printed(rule, 2*h))
            if yes != (n in proof.expected()[f, b, sx, proof.flags(x, y, z)]):
                raise ValueError('displayed condition', rule, x, y, z)
            tested += 1
    print(tested, 'printed conditions checked.', flush=True)


def reader():
    """Check all group selections, examples, matrices and both kinds of slices."""
    results = table('results', 422)
    sample = {r['geometries']: r for r in results}
    groups = table('groups', 422)
    for group in groups:
        row = sample[group['geometries']]
        site = None if group['case'] == 'all' else (group['case'], group['width_mm'])
        lines = query(*point(row), **options(row), site=site, horizontal=group['horizontal'],
                      problem=group['problem'], measurement=group['measurement'], limit=0)
        if not lines[0].endswith('eligible orders '+group['eligible_orders']):
            raise ValueError('eligible group', group)
        if group['status'] == 'no link':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', group)
        elif counts(lines[-1]) != (int(group['orders']), int(group['comparisons'])):
            raise ValueError('group', group)
    print(len(groups), 'group selections checked.', flush=True)
    examples = table('examples', 422)
    for row in examples:
        lines = query(*point(row), **options(row), order=int(row['order']))
        if counts(lines[2]) != (int(row['match']),)*2 or row['match'] == '1' and lines[5] != lines[7]:
            raise ValueError('example', row)
    print(len(examples), 'examples checked.', flush=True)
    index = {(r['profile'], r['shift_sign'], r['facing'], r['far']): r for r in results}
    matrices = 0
    for (code, row), sx, h, mode in product({r['profile']: r for r in results}.items(),
            (*proof.SIGNS, 'reported'), ('hidden', 'known'), ('position', 'combined')):
        lines = query(*point(row), shift_sign=sx, horizontal=h, measurement=mode, matrix=True)
        key = 'signed' if mode == 'combined' else h
        for f, line in zip(proof.MODES, lines[4:9], strict=True):
            actual = line.split()
            expected = [f] + [index[code, sx, f, b][key] for b in proof.MODES]
            if actual != expected:
                raise ValueError('matrix', actual, expected)
        matrices += 1
    print(matrices, 'matrices checked.', flush=True)
    slices = 0
    weights = {int(r['geometry']): int(r['orders']) for r in table('geometry', 422)}
    for d, (f, b, sx), axis in product((F(7, 10), F(3, 4), F(31, 40), F(4, 5), F(9, 10)),
                                        proof.OPTIONS, ('radius', 'lag')):
        fixed = F(1, 4)
        arg = 'lag' if axis == 'radius' else 'radius'
        lines = query(d, **{arg: fixed}, facing=f, far=b, shift_sign=sx)
        for line, (_, _, t) in zip(lines[2:], slice_at(d, fixed, axis), strict=True):
            r, v = (t, fixed) if axis == 'radius' else (fixed, t)
            code = proof.label(d, r, v)
            count = sum(weights[g] for g in proof.expected()[f, b, sx, code])
            if counts(line) != (count, count):
                raise ValueError('slice', d, f, b, sx, line)
        slices += 1
    print(slices, 'slices checked.')
    check_printed_rules()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('points', 'reader'))
    args = parser.parse_args()
    if args.mode == 'points':
        points()
    else:
        reader()
