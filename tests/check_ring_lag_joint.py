"""R428 extended checks. Run 'cells', 'marks' and 'reader' separately."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import pairwise

from physics_first.ring_lag_joint import COUNTS, H, plans, possible
from physics_first.ring_lag_joint_query import query
from physics_first.ring_lag_joint_regions import limits
from physics_first.ring_lag_plan import plans as earlier
from physics_first.ring_lag_plan_regions import bound_cuts
from tests import ring_lag_joint_cycles as proof
from tests.check_ring_lag_plan import read_marks
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import numbers
from tests.test_ring_lag_joint_archive import NUMBERS, report, rows


def cells():
    """Compare real mark intervals, short rules, prior controls and absolute cycles."""
    checked = Counter()
    for a, b, v in proof.prior.triples():
        result = proof.solve(a, b, v)
        for i, (key, n) in enumerate(proof.graph.OPTIONS):
            bit, pair = 1 << i, geometry()[n]
            direct = plans(pair, a, b, v)[key]
            old = earlier(pair, a, b, v)[key]
            rule = limits(n, a, b, v, key)
            first = next(((r, c) for r, c, mask in result.changes if mask & bit), None)
            if not ((direct.onset if direct else None) == rule.joint == first
                    and old.onset == rule.reading and bool(old.signed) == bool(direct)):
                raise ValueError('onset', n, key, a, b, v)
            checked['onsets'] += 1
            for eta in result.pieces():
                x, r, s, h = old.decisions(eta)
                j = bool(direct and direct.onset.admits(eta))
                independent = tuple(bool(mask & bit) for mask in result.decisions(eta))
                if not (x, r, s, j, h) == rule.decisions(eta) == independent:
                    raise ValueError('decision', n, key, a, b, v, eta)
                checked['decisions'] += 1
                checked['intersection_extra'] += r and s and not j
                checked['reading_extra'] += r and not j
                checked['sign_extra'] += s and not j
                checked['joint_over_exact'] += j and not x
    print(dict(checked))


def marks():
    """Every first attainable piece, excluded infimum and full-radius absence."""
    checked = Counter()
    for a, b, v in proof.prior.triples():
        result = proof.solve(a, b, v)
        for i, (key, n) in enumerate(proof.graph.OPTIONS):
            bit, pair = 1 << i, geometry()[n]
            first = next(((r, c) for r, c, mask in result.changes if mask & bit), None)
            if not first:
                if possible(pair, a, b, v, H, key):
                    raise ValueError('unexpected witness', n, key, a, b, v)
                checked['absent'] += 1
                continue
            radius, closed = first
            if not closed:
                if possible(pair, a, b, v, radius, key):
                    raise ValueError('excluded equality', n, key, a, b, v)
                checked['open'] += 1
            eta = radius if closed else next(t for t in result.pieces() if t > radius)
            example = possible(pair, a, b, v, eta, key)
            if not example:
                raise ValueError('missing witness', n, key, a, b, v, eta)
            read_marks(n, a, b, v, eta, key, 'reading', example)
            x, y = example.marks.a.lag, example.marks.b.lag
            if (x < 0, x == 0) != (y < 0, y == 0) or (x == y) != closed:
                raise ValueError('joint observation', example)
            checked['constructed'] += 1
            checked['positive_radius'] += radius > 0
            checked['different_offsets'] += x != y
    print(dict(checked))


def check_table(lines, answers, groups):
    """Parse all six rows, checking comparison counts, disjoint counts and minima."""
    exact, reading, sign, joint, hidden = answers
    labels = ('value', 'reading', 'sign', 'intersection', 'joint', 'hidden')
    bits_by_label = exact, reading, sign, reading & sign, joint, hidden
    for line, mode, bits in zip(lines, labels, bits_by_label, strict=True):
        cells, least = [], 'fail'
        for key, cost in zip(COUNTS, ('0', '1', '2', '4'), strict=True):
            r = groups[proof.graph.unpack(bits, key)]
            cells.append(r['comparisons']+'/'+r['disjoint'])
            if least == 'fail' and r['comparisons'] == '0':
                least = cost
        if line.split() != [mode, *cells, least]:
            raise ValueError('table', mode, line, cells, least)


def groups():
    """Each map and overall, including signs unavailable on the selected map."""
    scopes = {}
    samples = {}
    checked = Counter()
    for r in rows('results'):
        if r['mode'] == 'joint':
            samples.setdefault(numbers(r), (report(r), r['choice']))
    if len(samples) != 11:
        raise ValueError('missing joint selection')
    for r in rows('groups'):
        site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
        scope = r['horizontal'], r['problem'], r['measurement'], site
        scopes.setdefault(scope, {})[numbers(r)] = r
        p, key = samples[numbers(r)]
        lines = query(*p, key, 'joint', *scope, limit=0)
        if r['eligible_orders'] == '0':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', lines)
            checked['missing'] += 1
        else:
            counts = [t for k in ('orders', 'comparisons', 'disjoint') for t in (k, r[k])]
            if [s.split() for s in lines if s.startswith('joint ')] != [['joint', *counts]]:
                raise ValueError('reader counts', lines, counts)
        checked['groups'] += 1
    for scope, entries in scopes.items():
        h, problem, measurement, site = scope
        reports = list(proof.profiles().values())
        reports.extend(report(r) for r in rows('examples')
                       if r['mode'] == 'joint' and r['choice'] == 'none')
        for p in reports:
            lines = query(*p, mode='compare', horizontal=h, problem=problem,
                          measurement=measurement, site=site)
            if entries[()]['eligible_orders'] == '0':
                if lines[-1] != 'No signed circulation link on this map.':
                    raise ValueError('missing link in comparison')
                checked['missing_tables'] += 1
            else:
                check_table(lines[-6:], proof.solve(*p[:3]).decisions(p[3]), entries)
                checked['tables'] += 1
    print(dict(checked), flush=True)


def strips(lines, axis, cuts, at, groups):
    """Every positive contact belongs to the piece on its left. Check all merged pieces."""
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
        check_table(lines[j+2:j+8], bits, groups)
    return len(expected)


def onsets(a, b, v, truth):
    """Read every first radius with its attainment symbol, including the selection."""
    weights = {n: 10 if n != 177 else 6 for n in NUMBERS}
    lines = query(a, b, v, mode='onsets')[5:]
    for n, line in zip((None, *NUMBERS), lines, strict=True):
        label = ['selection'] if n is None else [str(n), '×', str(weights[n])]
        if line.split()[:-4] != label:
            raise ValueError('order inventory', line, label)
        for key, text in zip(COUNTS, line.split()[-4:], strict=True):
            mask = sum(1 << i for i, (k, m) in enumerate(proof.graph.OPTIONS)
                       if key == k and (n is None or n == m))
            first = next(((r, c) for r, c, hits in truth.changes if hits & mask), None)
            got = None
            if text != 'never':
                if text[0] not in ('≥', '>'):
                    raise ValueError('onset notation')
                got = F(text[1:]), text[0] == '≥'
            if first != got:
                raise ValueError('onset', a, b, v, n, key, text, first)
    return len(lines)*len(COUNTS)


def reader():
    groups()
    group = {numbers(r): r for r in rows('groups')
             if (r['case'], r['problem'], r['measurement'], r['horizontal']) ==
             ('all', 'pairs', 'position', 'hidden')}
    tally = Counter()
    for a, b in proof.prior.centers():
        values = proof.prior.bounds(a, b)
        cuts = values[::2]
        if not set(bound_cuts(a, b)) <= set(cuts):
            raise ValueError('bound cuts')
        radii = {F(0), H}
        for v in values:
            truth = proof.solve(a, b, v)
            tally['onset_labels'] += onsets(a, b, v, truth)
            eta = truth.pieces()[::2]
            radii.update(eta)
            lines = query(a, b, v, mode='radii')
            tally['radius_pieces'] += strips(lines, 'η', eta, truth.decisions, group)
            tally['radius_tables'] += 1
        for eta in proof.graph.interleave(sorted(radii)):
            lines = query(a, b, eta=eta, mode='bounds')
            tally['bound_pieces'] += strips(lines, 'ν', cuts,
                lambda v: proof.solve(a, b, v).decisions(eta), group)
            tally['bound_tables'] += 1
    print(dict(tally))


if __name__ == '__main__':
    modes = dict(cells=cells, marks=marks, reader=reader)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=modes)
    modes[parser.parse_args().mode]()
