"""Optional R421 cross-checks beyond the targeted suite. Run each mode separately."""
import argparse
from fractions import Fraction as F
from itertools import product
import re

from physics_first.ring_coupling import SELECTIONS, read
from physics_first.ring_signs import REPORTS, agrees, possible
from physics_first.ring_signs_query import query
from physics_first.ring_signs_regions import slice_at
from tests import ring_signs_cycles as graph
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_lag_archive import known
from tests.test_ring_signs_archive import answers, data, expected, flags, point


def check_points():
    """Compare the constructive solver to cycle feasibility at *every* sweep point."""
    checked = matched = 0
    results = expected()
    for x, y, z in graph.samples(graph.forms()):
        h = 1/(2+x)
        d, r, v = 2*h, y*h, z*h
        code = flags(x, y, z)
        for (n, pair), (kept, gaps), (sx, sy) in product(geometry().items(), SELECTIONS, REPORTS):
            item = possible(pair, d, r, v, kept, gaps, 'hidden', sx, sy)
            if bool(item) != (n in results[kept, gaps, sx, sy, code]):
                raise ValueError('cycle disagreement', n, d, r, v, kept, gaps, sx, sy)
            checked += 1
            if item is None:
                continue
            matched += 1
            cells, a, b = item
            if not agrees(sx, a.shift, b.shift) or not agrees(sy, a.lag, b.lag):
                raise ValueError('sign disagreement', item)
            for t in (a, b):
                if not (abs(t.shift) <= r and abs(t.lag) <= v and -h <= t.lag < h
                        and (t.facing+t.lag) % d == t.far):
                    raise ValueError('offset', t)
            if (cells[0] == cells[1]) != (n in known()):
                raise ValueError('horizontal phase', item)
            first = read(*pair[:2], d, cells[0], a)
            second = read(*pair[2:], d, cells[1], b)
            for reverse in (False, True):
                if first.saved(kept, gaps, reverse) != second.saved(kept, gaps, reverse):
                    raise ValueError('retained marks', first, second)
    if (checked, matched) != (1602300, 397572):
        raise ValueError('comparison inventory', checked, matched)
    print(f'{checked} comparisons, {matched} constructions checked in both directions.')


def counts(line):
    found = re.search(r'orders (\d+)    comparisons (\d+)$', line)
    if not found:
        raise ValueError('missing counts', line)
    return tuple(map(int, found.groups()))


def options(row):
    k, g, s, l = answers(row)
    return dict(kept=k, gaps=g, shift_sign=s, lag_sign=l)


def check_reader():
    """Exercise the regular R405 selection and rendering path, including missing links."""
    sample = {r['geometries']: r for r in data('results')}
    for group in data('groups'):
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
    print(len(data('groups')), 'group selections checked.', flush=True)
    for row in data('examples'):
        lines = query(*point(row), **options(row), order=int(row['order']))
        if counts(lines[2]) != (int(row['match']),)*2 or row['match'] == '1' and lines[5] != lines[7]:
            raise ValueError('example', row)
    print(len(data('examples')), 'examples checked.', flush=True)
    slices = 0
    for d, (sx, sy), fixed in product((F(4, 5), F(9, 10)), REPORTS, ('radius', 'lag')):
        t = F(101, 1000)
        lines = query(d, **{fixed: t}, shift_sign=sx, lag_sign=sy, gaps=True, limit=0)
        for line, (_, _, other) in zip(lines[2:], slice_at(d, t), strict=True):
            r, v = (t, other) if fixed == 'radius' else (other, t)
            n = sum(int(row['orders']) for row in data('geometry')
                    if possible(tuple(map(int, row['drawings'].split())), d, r, v,
                                'difference', True, 'hidden', sx, sy))
            if counts(line) != (n, n):
                raise ValueError('slice', line)
        slices += 1
    print(slices, 'slices checked.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('points', 'reader'))
    args = parser.parse_args()
    if args.mode == 'points':
        check_points()
    else:
        check_reader()
