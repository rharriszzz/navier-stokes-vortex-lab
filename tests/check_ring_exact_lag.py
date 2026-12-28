"""R425. Extended checks of the two constructions and the reader, run one mode at a time."""
import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
from itertools import chain, product

from physics_first.ring_exact_lag import branches, possible
from physics_first.ring_exact_lag_query import query
from physics_first.ring_exact_lag_regions import intervals, separation
from physics_first.ring_hidden import PATTERNS
from tests import ring_exact_lag_cycles as proof
from tests import ring_exact_lag_sweep as sweep
from tests.ring_exact_lag_rules import check_plans
from tests.check_ring_intervals import counts, triple
from tests.test_ring_exact_lag_archive import MODES, center, numbers, report, rows, totals
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import answer, record
from tests.test_ring_lag_archive import known


def check_sweep():
    """Invert each strict branch in the (a,b) plane and compare on the entire grid."""
    data = proof.decisions()
    checked = positive = 0
    for x, z, grid, fixed, left, right in proof.sweep():
        h = 1/(2+x)
        rows = [[0]*(len(grid)+1) for _ in grid]
        for bit, (label, choice, n) in enumerate(proof.OPTIONS):
            lag = proof.DIRECTIONS[label]*z*h
            # Use both lifts at z = 1 here. Only −h may be supplied to the reader.
            for branch in branches(geometry()[n], 2*h, lag)[choice]:
                start = bisect_right(grid, branch.min_b/h)
                stop = bisect_left(grid, branch.max_a/h)
                for i in range(stop):
                    rows[i][start] |= 1 << bit
        for i, row in enumerate(rows):
            bits = 0
            for j, added in enumerate(row[:-1]):
                bits |= added
                if i <= j:
                    if bits != data[fixed | left[i] | right[j]][0]:
                        raise ValueError('disagreement at fixed lag', x, z, grid[i], grid[j])
                    checked += len(proof.OPTIONS)
                    positive += bits.bit_count()
    if (checked, positive) != (49118328, 20979221):
        raise ValueError('fixed-lag inventory')
    print(checked, 'fixed-lag decisions including', positive, 'positive, both raw half steps.', flush=True)


def points():
    """Read every positive witness at the cycle representatives from absolute coordinates."""
    check_sweep()
    expected = proof.decisions()
    calls = checked = 0
    for code, (x, z, u, v) in proof.supports()[0].items():
        h = 1/(2+x)
        d, a, b = 2*h, u*h, v*h
        for bit, (label, choice, n) in enumerate(proof.OPTIONS):
            lag = proof.DIRECTIONS[label]*z*h
            if lag == h:
                lag = -h
            item = possible(geometry()[n], d, a, b, lag, choice)
            calls += 1
            if bool(item) != bool(expected[code][0] & (1 << bit)):
                raise ValueError('cycle decision', d, a, b, lag, choice, n)
            if not item:
                continue
            checked += 1
            phases = []
            for cell, layout in zip(item.x, (item.a, item.b), strict=True):
                p, q, s, value = layout
                if not (a <= s <= b and value == lag and 0 <= p < d and 0 <= q < d
                        and (q-p+h) % d-h == lag):
                    raise ValueError('calibration', d, a, b, lag, item)
                phases.append((PATTERNS[cell].sample(d), p, q, s))
            if (phases[0][0] == phases[1][0]) != (n in known()):
                raise ValueError('horizontal alignment', n, item)
            for reverse in (False, True):
                marks = [(r['steps'], r['start'], r['end'], answer(r['gaps'], choice))
                         for r in record(n, d, phases, reverse)]
                if marks[0] != marks[1]:
                    raise ValueError('absolute marks', marks, choice, item)
    if (calls, checked) != (626920, 237803):
        raise ValueError('construction inventory')
    print(calls, 'calls including', checked, 'positive constructions checked in both directions.')


def windows():
    """Check open bands against the second projection, including every gap and singleton."""
    data = proof.decisions()
    paths, reports, lifted = sweep.sequences()
    seen = count = 0
    for codes, p in paths.items():
        h, w, a, b = p
        unit = 2*h+w
        delta = F(2*h, unit)
        levels = [m/unit for m in sweep.sequence(*p, levels=True)]
        lags = [-t for t in reversed(levels[1:])]+levels[:-1]
        index = {t: j for j, t in enumerate(lags)}
        index[levels[-1]] = len(lags)
        actual = [0]*len(lags)
        for g, n in enumerate(proof.NUMBERS):
            options = intervals(geometry()[n], delta, F(a, unit), F(b, unit))
            for choice, spans in options.items():
                bit = 1 << (g+proof.COUNTS.index(choice)*len(proof.NUMBERS))
                for span in spans:
                    start = index[span.lo]+int(not span.closed)
                    end = index[span.hi]
                    if start >= end or span.closed and start != 0:
                        raise ValueError('empty interval or bad contact', p, span)
                    for i in range(start, end):
                        actual[i] |= bit
        predicted = [data[c][0] & proof.MASK for c in reversed(codes[1:])]
        predicted.extend(data[c][0] >> proof.WIDTH for c in codes[:-1])
        if predicted != actual:
            raise ValueError('projection disagrees with cycles', p, predicted, actual)
        count += len(lags)*proof.WIDTH
        seen += 1
        if seen%5000 == 0:
            print(seen, 'sequences checked.', flush=True)
    if (reports, lifted, seen, count) != (806153, 18964529, 36645, 43198176):
        raise ValueError('projection inventory')
    print(reports, 'center reports,', lifted, 'lifted tuples,', seen, 'distinct sequences.')
    print(count, 'band decisions, including all contacts and the single half-step representative.')


def closed_ranges():
    """Invert the cycle regions independently on every lifted endpoint grid.

    For each a, find the last b that separates. Keep the first occurrence
    of each distinct right endpoint. These are the maximal safe reports.
    """
    pools = (set(proof.NUMBERS), known(), {1425})
    selections = []
    for field, key in enumerate(proof.COUNTS):
        for pool in pools:
            mask = sum(1 << (7*field+j) for j, n in enumerate(proof.NUMBERS) if n in pool)
            selections.append((mask, key, tuple(geometry()[n] for n in pool)))
    data = proof.decisions()
    checks = contacts = 0
    for x, z, grid, fixed, left, right in proof.sweep():
        h = 1/(2+x)
        points = [t*h for t in grid]
        for offset, sign in ((0, -1), (proof.WIDTH, 1)):
            if sign == 1 and z in (0, 1):
                continue
            # Every conflict is preserved by enlarging [a,b].
            cells = [[data[fixed | end | r][0] >> offset for r in right[i:]]
                     for i, end in enumerate(left)]
            for mask, key, pairs in selections:
                expected = []
                last = -1
                for i, row in enumerate(cells):
                    j = next((k for k, t in enumerate(row, i) if t & mask), len(points))-1
                    if i <= j and j > last:
                        expected.append((points[i], points[j]))
                        last = j
                actual = separation(pairs, 2*h, sign*z*h, key)
                if actual != tuple(expected):
                    raise ValueError('maximal separating ranges', x, z, sign, key, mask, expected, actual)
                checks += 1
                contacts += len(actual)
    print(checks, 'maximal-range lists with', contacts, 'closed intervals.', flush=True)


def groups():
    """Query every recorded scope, including sites without a signed link."""
    sample = {}
    for r in rows('results'):
        sample.setdefault(numbers(r), (report(r), r['choice'], r['mode']))
    checked = missing = 0
    for r in rows('groups'):
        p, key, mode = sample[numbers(r)]
        site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
        lines = query(*p, key, mode, r['horizontal'], r['problem'], r['measurement'], site, limit=0)
        if not int(r['eligible_orders']):
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', lines)
            missing += 1
        elif counts(lines[-1]) != triple(r):
            raise ValueError('group counts', r, lines)
        checked += 1
    if (checked, missing) != (3784, 344):
        raise ValueError('group inventory')
    print(checked, 'group queries including', missing, 'missing-link cases.', flush=True)


def read_bands():
    """Check the complete band and threshold text against the independent archive tests."""
    reports = {}
    for r in rows('ranges'):
        reports.setdefault((center(r), r['choice']), {})[int(r['geometry'])] = r
    weights = {int(r['geometry']): int(r['orders']) for r in rows('geometry')}
    checked = 0
    for ((d, a, b), key), group in reports.items():
        text = query(d, a, b, choice=key)
        if not F(2, 3) < d < 1:
            if text[-1] != 'No match at any lag.':
                raise ValueError('spacing', text)
        else:
            lines = iter(text[-3*len(group):])
            for n, row in group.items():
                item = next(lines).split()
                if item[:5] != ['geometry', str(n), 'comparisons', str(weights[n]), 'λ']:
                    raise ValueError('band inventory', item)
                if ' '.join(item[5:]) != (row['bands'] or 'none'):
                    raise ValueError('open bands', item)
                for sy in proof.DIRECTIONS:
                    if next(lines).split() != [sy, row[sy+'_union'], '/', row[sy+'_sign']]:
                        raise ValueError('threshold', row)
        checked += 1
    print(checked, 'band and threshold displays.', flush=True)


def check_table(lines, p, measurement, horizontal):
    """Read the actual three printed rows against cycle decisions and certified maxima."""
    masks = sweep.answers(*p)
    for mode, bits, text in zip(MODES, masks, lines, strict=True):
        items = []
        least = 'fail'
        for key, cost in zip(proof.COUNTS, ('0', '1', '2', '4'), strict=True):
            group = totals()[proof.unpack(bits, key), measurement, horizontal]
            if least == 'fail' and group['comparisons'] == '0':
                least = cost
            items.append(group['comparisons']+'/'+group['disjoint'])
        if text.split() != [mode, *items, least]:
            raise ValueError('comparison or minimum', p, measurement, horizontal, text, items, least)


def tables():
    """Check single bounds and all printed bound ranges, including endpoints."""
    samples = tables = pieces = 0
    for item in chain(rows('results'), rows('examples')):
        if item['choice'] != 'none' or item['mode'] != 'exact':
            continue
        p = d, a, b, lag, bound = report(item)
        samples += 1
        for measurement, horizontal in product(('position', 'combined'), ('hidden', 'known')):
            lines = query(*p, mode='compare', measurement=measurement, horizontal=horizontal)
            check_table(lines[-3:], p, measurement, horizontal)
            tables += 1

        # A full-scope bound partition must also work after every group filter.
        lines = query(d, a, b, lag, mode='bounds')
        start = abs(lag)
        parts = [i for i, line in enumerate(lines) if line.startswith('ν ')]
        for j, i in enumerate(parts):
            label = lines[i][2:]
            if not j:
                if label != f'{{{start}}}':
                    raise ValueError('lowest compatible bound', lines[i])
                end = start
            else:
                if label[0] != '(' or label[-1] != ']':
                    raise ValueError('endpoint type', label)
                lo, end = map(F, label[1:-1].split(', '))
                if lo != start or lo >= end:
                    raise ValueError('partition', label)
                # U and S can only grow. Check the first open piece above lo
                # against the last point, so no interior change can be hidden.
                if F(2, 3) < d < 1:
                    cuts = sweep.track(d, a, b)[0]
                    first = (lo+min(end, cuts[bisect_right(cuts, lo)]))/2
                    if sweep.answers(d, a, b, lag, first) != sweep.answers(d, a, b, lag, end):
                        raise ValueError('missed interior change', p, lo, end)
            check_table(lines[i+2:i+5], (d, a, b, lag, end), 'position', 'hidden')
            pieces += 1
            start = end
        if start != d/2:
            raise ValueError('incomplete range', lines)
    if (samples, tables) != (1059, 4236):
        raise ValueError('reader inventory')
    print(tables, 'comparison tables and', pieces, 'bound pieces for', samples, 'reports.', flush=True)


def planning():
    profiles = checked = 0
    for r in rows('planning'):
        profiles += 1
        for measurement, horizontal in product(('position', 'combined'), ('known', 'hidden')):
            lines = query(*center(r), bound=F(r['nu']), mode='plan',
                          measurement=measurement, horizontal=horizontal)
            label = r['saved']
            group = 'combined' if measurement == 'combined' else horizontal+'_x'
            text = lines[-2 if label == 'value' else -1]
            cells = []
            for key in proof.COUNTS:
                mask = tuple(map(int, r[key].split()))
                info = totals()[mask, measurement, horizontal]
                cells.append(info['comparisons']+'/'+info['disjoint'])
            if text.split() != [label, *cells, r[group]]:
                raise ValueError('advance choice', r, text)
            checked += 1
    if profiles != 66 or check_plans() != (806153, 18964529, 36645, 23):
        raise ValueError('planning inventory')
    print(checked, 'prospective rows and 18964529 decisions before reading λ.', flush=True)


def reader():
    groups()
    read_bands()
    tables()
    closed_ranges()
    planning()


if __name__ == '__main__':
    modes = dict(points=points, bands=windows, reader=reader)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=modes)
    modes[parser.parse_args().mode]()
