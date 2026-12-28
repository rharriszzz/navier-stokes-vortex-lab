"""R427 extended checks on the offset intervals, absolute marks and reader."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import chain, pairwise, product

from physics_first.ring_exact_lag_regions import plan
from physics_first.ring_hidden import PATTERNS
from physics_first.ring_intervals import possible as bounded
from physics_first.ring_lag_arc_regions import limits as fixed
from physics_first.ring_lag_plan import D, H, plans, possible
from physics_first.ring_lag_plan_query import query
from physics_first.ring_lag_plan_regions import bound_cuts, limits
from tests import ring_lag_plan_cycles as proof
from tests.test_ring_hidden_archive import geometry
from tests.test_ring_intervals_archive import answer, numbers, record
from tests.test_ring_lag_archive import known
from tests.test_ring_lag_plan_archive import COUNTS, MODES, NUMBERS, report, rows, totals


def cells():
    """Compare every infimum and membership decision against the absolute cycles."""
    checked = Counter()
    for a, b, v in proof.triples():
        truth = proof.solve(a, b, v)
        prior = plan(geometry(), D, a, b, v)
        for i, (key, n) in enumerate(proof.OPTIONS):
            bit, pair = 1 << i, geometry()[n]
            found = plans(pair, a, b, v)[key]
            compact = limits(n, a, b, v, key)
            first = next(((r, c) for r, c, hits in truth.changes if hits & bit), None)
            if not (found.onset == compact.onset == first
                    and bool(found.signed) == compact.sign == bool(truth.sign & bit)):
                raise ValueError('onset or sign', a, b, v, key, n)
            checked['onsets'] += 1
            for eta in truth.pieces():
                bits = tuple(bool(q & bit) for q in truth.decisions(eta))
                if not found.decisions(eta) == compact.decisions(eta) == bits:
                    raise ValueError('decision', a, b, v, eta, key, n)
                checked['decisions'] += 1

            exact, _, sign, hidden = found.decisions(H)
            if (exact, sign, hidden) != (n in prior['value'][key], n in prior['sign'][key],
                                        bool(bounded(pair, D, a, b, v, key))):
                raise ValueError('earlier plan', a, b, v, key, n)
            # The centered arc represents the whole independent bound. Two
            # one-sided arcs recover the sign test by openness at their ends.
            zero, union, arc = fixed(n, pair, a, b, 0, key).decisions(v)
            halves = [fixed(n, pair, a, b, x, key).decisions(v/2)[2] for x in (-v/2, v/2)]
            if (zero, union, arc, any(halves)) != (False, exact, hidden, sign):
                raise ValueError('earlier arcs', a, b, v, key, n)
            checked['arcs'] += 3
    print(dict(checked))


def read_marks(n, a, b, v, eta, key, mode, example):
    """Re-read absolute positions and shifted references in both directions."""
    item, ell = example
    numeric = mode in ('value', 'reading')
    if numeric != (ell is not None) or numeric and not -H <= ell < H:
        raise ValueError('reading', example)
    phases = []
    for cell, side in zip(item.x, (item.a, item.b), strict=True):
        p, q, s, lag = side
        if not (0 <= p < D and 0 <= q < D and a <= s <= b and -v <= lag <= v
                and -H <= lag < H and (q-p-lag) % D == 0):
            raise ValueError('true lag', n, example)
        if numeric:
            distance = min(abs(q-p-ell+k*D) for k in (-1, 0, 1))
            if distance > (eta if mode == 'reading' else 0):
                raise ValueError('circular error', n, example, eta)
        phases.append((PATTERNS[cell].sample(D), p, q, s))
    if (phases[0][0] == phases[1][0]) != (n in known()):
        raise ValueError('alignment', n, example)
    if mode == 'sign' and item.a.lag*item.b.lag <= 0:
        raise ValueError('sign', n, example)
    for reverse in (False, True):
        u, z = record(n, D, phases, reverse)
        if (any(u[k] != z[k] for k in ('steps', 'start', 'end'))
                or answer(u['gaps'], key) != answer(z['gaps'], key)):
            raise ValueError('marks', n, key, example, u, z)


def marks():
    """Check the first admissible piece, excluded contacts and earlier instruments."""
    checked = Counter()
    for a, b, v in proof.triples():
        truth = proof.solve(a, b, v)
        for i, (key, n) in enumerate(proof.OPTIONS):
            pair, bit = geometry()[n], 1 << i
            first = next(((r, c) for r, c, hits in truth.changes if hits & bit), None)
            if not first:
                if possible(pair, a, b, v, H, key):
                    raise ValueError('unexpected witness')
                checked['absent'] += 1
                continue
            r, closed = first
            if not closed and possible(pair, a, b, v, r, key):
                raise ValueError('boundary attained')
            eta = r if closed else next(t for t in truth.pieces() if t > r)
            for mode, hits in zip(MODES, truth.decisions(eta), strict=True):
                example = possible(pair, a, b, v, eta, key, mode)
                if bool(example) != bool(hits & bit):
                    raise ValueError('existence', n, key, mode, a, b, v, eta)
                if not example:
                    continue
                read_marks(n, a, b, v, eta, key, mode, example)
                checked[mode] += 1
                if mode == 'reading':
                    x, y = example.marks.a.lag, example.marks.b.lag
                    checked['distinct_lags'] += x != y
                    checked['opposite_signs'] += x*y < 0
                    checked['outside_bound'] += abs(example.ell) > v
    print(dict(checked))


def check_table(lines, answers, groups):
    """Parse the four rows, checking comparison counts, disjoint counts and minima."""
    for line, mode, bits in zip(lines, MODES, answers, strict=True):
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
        samples.setdefault(numbers(r), (report(r), r['choice'], r['mode']))
    for r in rows('groups'):
        site = None if r['case'] == 'all' else (r['case'], F(r['width_mm']))
        scope = r['horizontal'], r['problem'], r['measurement'], site
        scopes.setdefault(scope, {})[numbers(r)] = r
        p, key, mode = samples[numbers(r)]
        lines = query(*p[:3], p[3] if mode == 'reading' else None, key, mode, *scope, limit=0)
        if r['eligible_orders'] == '0':
            if lines[-1] != 'No signed circulation link on this map.':
                raise ValueError('missing link', lines)
            checked['missing'] += 1
        else:
            counts = [t for k in ('orders', 'comparisons', 'disjoint') for t in (k, r[k])]
            if [s.split() for s in lines if s.startswith(mode+' ')] != [[mode, *counts]]:
                raise ValueError('reader counts', lines, counts)
        checked['groups'] += 1
    for scope, entries in scopes.items():
        h, problem, measurement, site = scope
        reports = list(proof.profiles().values())
        if problem == 'pairs' and site is None:
            reports.extend(report(r) for r in rows('examples')
                           if r['mode'] == 'reading' and r['choice'] == 'none')
        for p in reports:
            lines = query(*p, mode='compare', horizontal=h, problem=problem,
                          measurement=measurement, site=site)
            if entries[()]['eligible_orders'] == '0':
                if lines[-1] != 'No signed circulation link on this map.':
                    raise ValueError('missing link in comparison')
                checked['missing_tables'] += 1
            else:
                check_table(lines[-4:], proof.solve(*p[:3]).decisions(p[3]), entries)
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
        check_table(lines[j+2:j+6], bits, groups)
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
            mask = sum(1 << i for i, (k, m) in enumerate(proof.OPTIONS)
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
    group = {mask: r for (mask, m, h), r in totals().items() if (m, h) == ('position', 'hidden')}
    tally = Counter()
    for a, b in proof.centers():
        values = proof.bounds(a, b)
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
