"""R429 extended checks. Run each selection separately under the replay limits."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import pairwise

from physics_first.ring_lag_band import H, plans, possible
from physics_first.ring_lag_band_query import query
from physics_first.ring_lag_band_regions import limits
from tests import ring_lag_band_cycles as proof
from tests.check_ring_lag_plan import read_marks
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import numbers
from tests.test_ring_lag_band_archive import COUNTS, NUMBERS, report, rows


def cells():
    """Compare all direct intervals, reduced rules and independent cycle decisions."""
    counts = Counter()
    for a, b, v, tau in proof.reports():
        truth = proof.solve(a, b, v, tau)
        expected = [(eta, truth.decisions(eta)) for eta in truth.pieces()]
        for i, (key, n) in enumerate(proof.graph.OPTIONS):
            bit = 1 << i
            path = plans(geometry()[n], a, b, v, tau)[key]
            rule = limits(n, a, b, v, tau, key)
            t = next(((r, c) for r, c, mask in truth.changes if mask & bit), None)
            if not (path.onset if path else None) == rule.band == t:
                raise ValueError('threshold', a, b, v, tau, n, key, path, rule, t)
            counts['onsets'] += 1
            for eta, bits in expected:
                values = tuple(bool(m & bit) for m in bits)
                if values != rule.decisions(eta) or values[5] != bool(path and path.onset.admits(eta)):
                    raise ValueError('decision', a, b, v, tau, eta, n, key)
                counts['decisions'] += 1
        for eta, (x, r, s, j, c, t, h) in expected:
            counts['band_over_exact'] += (t & ~x).bit_count()
            counts['band_over_joint'] += (t & ~j).bit_count()
            counts['reading_only'] += (r & ~t).bit_count()
            counts['category_only'] += (c & ~t).bit_count()
            counts['intersection_extra'] += (c & r & ~t).bit_count()
            if tau:
                counts['positive_band_omissions'] += (r & ~t).bit_count()
    print(dict(counts))


def marks(part):
    """Check every first construction and every absence in disjoint batches."""
    counts = Counter()
    for index, (a, b, v, tau) in enumerate(proof.reports()):
        if index % 3 != part:
            continue
        truth = proof.solve(a, b, v, tau)
        radii = truth.pieces()
        for i, (key, n) in enumerate(proof.graph.OPTIONS):
            bit, pair = 1 << i, geometry()[n]
            t = next(((r, c) for r, c, mask in truth.changes if mask & bit), None)
            if t is None:
                if possible(pair, a, b, v, tau, H, key):
                    raise ValueError('full-radius match', n, key, a, b, v, tau)
                counts['absent'] += 1
                continue
            radius, closed = t
            if not closed:
                if possible(pair, a, b, v, tau, radius, key):
                    raise ValueError('excluded endpoint', n, key, a, b, v, tau)
                counts['open'] += 1
            eta = radius if closed else next(t for t in radii if t > radius)
            example = possible(pair, a, b, v, tau, eta, key)
            if example is None:
                raise ValueError('missing construction', n, key, a, b, v, tau, eta)
            read_marks(n, a, b, v, eta, key, 'reading', example)
            x, y = example.marks.a.lag, example.marks.b.lag
            if (x < -tau, x > tau) != (y < -tau, y > tau) or (x == y) != closed:
                raise ValueError('category or attainment', n, key, example)
            counts['constructed'] += 1
            counts['positive_radius'] += radius > 0
            counts['different_offsets'] += x != y
            counts['opposite_signs'] += x*y < 0
    print(dict(counts))


def table(lines, answers, entries):
    """Check all four choices and the minimum in each of the eight rows."""
    x, r, s, j, c, t, h = answers
    labels = ('value', 'reading', 'sign', 'joint', 'category', 'intersection', 'band', 'hidden')
    for line, label, bits in zip(lines, labels, (x, r, s, j, c, r & c, t, h), strict=True):
        cells, least = [], 'fail'
        for key, cost in zip(COUNTS, ('0', '1', '2', '4'), strict=True):
            row = entries[proof.graph.unpack(bits, key)]
            cells.append(row['comparisons']+'/'+row['disjoint'])
            if least == 'fail' and row['comparisons'] == '0':
                least = cost
        if line.split() != [label, *cells, least]:
            raise ValueError('table', label, line, cells, least)


def groups():
    """Check every scope, each individual set and all complete comparisons."""
    scopes, samples, tally = {}, {}, Counter()
    for row in rows('results'):
        if row['mode'] == 'band':
            samples.setdefault(numbers(row), (report(row), row['choice']))
    if len(samples) != 11:
        raise ValueError('missing selection')
    for row in rows('groups'):
        site = None if row['case'] == 'all' else (row['case'], F(row['width_mm']))
        scope = row['horizontal'], row['problem'], row['measurement'], site
        scopes.setdefault(scope, {})[numbers(row)] = row
        p, key = samples[numbers(row)]
        lines = query(*p, key, 'band', *scope, limit=0)
        if row['eligible_orders'] == '0':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', lines)
            tally['missing'] += 1
        else:
            counts = [t for k in ('orders', 'comparisons', 'disjoint') for t in (k, row[k])]
            if [s.split() for s in lines if s.startswith('band ')] != [['band', *counts]]:
                raise ValueError('reader counts', lines, counts)
        tally['groups'] += 1
    reports = list(proof.profiles().values())
    reports.extend(report(r) for r in rows('examples') if r['mode'] == 'band' and r['choice'] == 'none')
    for (h, problem, measurement, site), entries in scopes.items():
        for p in reports:
            lines = query(*p, mode='compare', horizontal=h, problem=problem,
                          measurement=measurement, site=site)
            if entries[()]['eligible_orders'] == '0':
                if lines[-1] != 'No signed circulation link on this map.':
                    raise ValueError('missing link in comparison')
                tally['missing_tables'] += 1
            else:
                table(lines[-8:], proof.solve(*p[:4]).decisions(p[4]), entries)
                tally['tables'] += 1
    print(dict(tally), flush=True)


def overall():
    return {numbers(row): row for row in rows('groups') if
            (row['case'], row['problem'], row['measurement'], row['horizontal'])
            == ('all', 'pairs', 'position', 'hidden')}


def strips(lines, axis, cuts, at, entries):
    """Compute open and contact answers first. Check merged endpoint notation."""
    expected = [(F(0), F(0), at(F(0)))]
    for lo, hi in pairwise(cuts):
        bits = at(hi)
        if at((lo+hi)/2) != bits:
            raise ValueError('unrepresented contact', axis, lo, hi)
        if lo and expected[-1][2] == bits:
            lo = expected.pop()[0]
        expected.append((lo, hi, bits))
    indices = [j for j, line in enumerate(lines) if line.startswith(axis+' ')]
    for j, (lo, hi, bits) in zip(indices, expected, strict=True):
        text = lines[j][2:]
        if hi:
            if (not text.startswith('(') or not text.endswith(']')
                    or tuple(map(F, text[1:-1].split(', '))) != (lo, hi)):
                raise ValueError('piece', axis, text, lo, hi)
        elif text != '{0}':
            raise ValueError('zero value', axis, text)
        table(lines[j+2:j+10], bits, entries)
    return len(expected)


def reader():
    groups()
    entries, tally = overall(), Counter()
    for a, b in proof.prior.centers():
        values = proof.prior.bounds(a, b)
        for fixed in values:
            cuts = sorted(set(values[::2]) | {fixed})
            # Check both relative orders even within a single original strip.
            for axis in ('τ', 'ν'):
                section = {}
                for u in proof.graph.interleave(cuts):
                    v, t = (fixed, u) if axis == 'τ' else (u, fixed)
                    section[u] = proof.solve(a, b, v, t)
                radii = sorted({x for truth in section.values() for x in truth.pieces()[::2]})
                for eta in proof.graph.interleave(radii):
                    if axis == 'τ':
                        lines = query(a, b, nu=fixed, eta=eta, mode='bands')
                    else:
                        lines = query(a, b, tau=fixed, eta=eta, mode='bounds')
                    tally[axis+'_pieces'] += strips(lines, axis, cuts,
                        lambda z: section[z].decisions(eta), entries)
                    tally[axis+'_tables'] += 1
    print(dict(tally))


def radii():
    """Compare every onset label and radius slice against absolute cycles."""
    entries, tally = overall(), Counter()
    weights = {n: 10 if n != 177 else 6 for n in NUMBERS}
    filters = {(n, key): sum(1 << i for i, (k, m) in enumerate(proof.graph.OPTIONS)
                             if key == k and (n is None or n == m))
               for n in (None, *NUMBERS) for key in COUNTS}
    for p in proof.reports():
        truth = proof.solve(*p)
        lines = query(*p, mode='onsets')[5:]
        for n, line in zip((None, *NUMBERS), lines, strict=True):
            label = ['selection'] if n is None else [str(n), '×', str(weights[n])]
            if line.split()[:-4] != label:
                raise ValueError('order inventory', line, label)
            for key, text in zip(COUNTS, line.split()[-4:], strict=True):
                first = next(((r, c) for r, c, hits in truth.changes
                              if hits & filters[n, key]), None)
                got = None
                if text != 'never':
                    if text[0] not in ('≥', '>'):
                        raise ValueError('onset notation')
                    got = F(text[1:]), text[0] == '≥'
                if first != got:
                    raise ValueError('onset', p, n, key, text, first)
                tally['onset_labels'] += 1
        lines = query(*p, mode='radii')
        tally['radius_pieces'] += strips(lines, 'η', truth.pieces()[::2], truth.decisions, entries)
        tally['radius_tables'] += 1
    print(dict(tally))


if __name__ == '__main__':
    modes = dict(cells=cells, reader=reader, radii=radii)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=(*modes, 'marks0', 'marks1', 'marks2'))
    part = parser.parse_args().part
    if part in modes:
        modes[part]()
    else:
        marks(int(part[-1]))
