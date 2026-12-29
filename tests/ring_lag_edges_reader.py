"""Read the R431 tables from printed numbers, including filtered intervals and IDs."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import product
import re

from physics_first.ring_lag_edges_query import query
from tests import ring_lag_edges_cycles as proof
from tests.test_ring_alignment_archive import SCOPES, scope
from tests.test_ring_arrows_archive import eligible
from tests.test_ring_coexist_archive import tag
from tests.test_ring_components_archive import orders
from tests.test_ring_lag_archive import selected
from tests.test_ring_lag_edges_archive import advance, report, rows
from tests.test_ring_lag_plan_archive import COUNTS

graph = proof.graph
TOTALS = [key for key in SCOPES if key[0] == 'pairs' and key[1][0] == 'all']


def parse(text):
    if text.startswith('{') and text.endswith('}'):
        x = F(text[1:-1])
        return x, x, True, True
    if text[0] not in '[(' or text[-1] not in ')]':
        raise ValueError('interval', text)
    u, v = map(F, text[1:-1].split(', '))
    if u >= v:
        raise ValueError('nonpositive interval', text)
    return u, v, text[0] == '[', text[-1] == ']'


@cache
def scores(key, group):
    ids = sorted(selected(key, group))
    n = len({(tag(orders()[i]), orders()[i]['accurate']) for i in ids})
    return len(ids), n, ' '.join(map(str, ids)) or 'none'


@cache
def entries(key, bits):
    return tuple(scores(key, graph.unpack(bits, c)) for c in COUNTS)


def read(lines, key, choice, bits, counts, dimensions=1):
    """Check the printed decisions and return the axis labels."""
    labels = next(lines).split(' | ')
    labels, data = labels[:dimensions], labels[dimensions:]
    counts['lines'] += 1
    if bits is None:
        if data != ['impossible calibration']:
            raise ValueError('calibration', labels, data)
        counts['impossible'] += 1
    elif not eligible(*key[:3]):
        if data != ['no signed circulation link']:
            raise ValueError('missing signed link', key, labels, data)
        counts['missing'] += 1
    else:
        values = entries(key, bits)
        ids = values[COUNTS.index(choice)][2]
        least = next((c for c, (n, _, _) in zip('0124', values, strict=True) if not n), 'fail')
        state = 'separated' if ids == 'none' else 'match'
        if data != [*(f'{n}/{k}' for n, k, _ in values), least, state]:
            raise ValueError('totals', key, choice, labels, data, values)
        if next(lines) != '  saved order IDs '+ids:
            raise ValueError('order IDs', key, choice, labels, ids)
        counts[state] += 1
    return labels


def printed(key, choice, a, b, v, eta, **kw):
    problem, site, mode, h = key
    where = None if site[0] == 'all' else (site[0], F(site[1]))
    lines = query(a, b, v, eta, choice=choice, problem=problem, site=where,
                  measurement=mode, horizontal=h, ids=True, **kw)
    if not lines[0].endswith(f'eligible orders {len(eligible(*key[:3]))}'):
        raise ValueError('eligibility', key, lines)
    if 'direction' in kw and lines[7] != kw['direction']:
        raise ValueError('direction', key, lines)
    return iter(lines[8:])


def fixed(counts):
    profiles = {r['profile']: report(r) for r in rows('minimum') if r['report'] == 'profile'}
    for r in rows('by_map'):
        key = scope(r)
        a, b, v, m, p, d, ell, eta = point = profiles[r['profile']]
        bits = proof.answer(*point)
        for k in COUNTS:
            lines = printed(key, k, a, b, v, eta, edges=(m, p), direction=d, ell=ell, limit=0)
            x, = read(lines, key, k, bits, counts)
            if F(x) != ell or not next(lines).startswith('Possible true offsets') or next(lines, None):
                raise ValueError('fixed report', point, key)
            counts['fixed'] += 1


@cache
def relevant(key):
    return sum(1 << i for i, (_, n) in enumerate(graph.OPTIONS) if scores(key, (n,))[0])


def collapse(values):
    """Merge consecutive cells with identical four sets of orders or identical columns."""
    out = []
    for (a, b, l, r), bits in values:
        if out and out[-1][1] == bits:
            (a, _, l, _), _ = out.pop()
        out.append(((a, b, l, r), bits))
    return out


def ranges(counts):
    scans = {(*report(r)[:6], F(r['eta'])) for r in rows('minimum')}
    for a, b, v, m, p, d, eta in sorted(scans):
        full = proof.sweep((a, b, v, m, p, d), eta)
        for key in TOTALS:
            ref = collapse((tuple(s), None if x is None else x & relevant(key)) for *s, x in full)
            for k in COUNTS:
                lines = printed(key, k, a, b, v, eta, view='ranges', edges=(m, p), direction=d)
                for s, bits in ref:
                    label, = read(lines, key, k, bits, counts)
                    if parse(label) != s:
                        raise ValueError('reading interval', label, s)
                if next(lines, None) is not None:
                    raise ValueError('extra ranges', key, k)
                counts['ranges'] += 1


def edge_reference(a, b, v, d, ell, eta):
    """All absolute cuts and arc endpoints, without using any saved edge partition."""
    unit, atoms = proof.cells(a, b, v, v, v, 'unresolved')
    ends = {F(t, unit) for x in atoms for t in x[:2]} | {F(0), -proof.H, proof.H}
    ends.update(ell+r+j for r in (-eta, eta) for j in (-proof.D, 0, proof.D)
                if -proof.H < ell+r+j < proof.H)

    def cells(side):
        prev = None
        for x in sorted(side):
            if prev is not None:
                yield (prev, x, False, False), (prev+x)/2
            yield (x, x, True, True), x
            prev = x

    ys = list(cells({x for x in ends if x >= 0}))
    return [(s, [(t, proof.answer(a, b, v, m, p, d, ell, eta)) for t, p in ys])
            for s, m in cells({-x for x in ends if x <= 0})]


def edges(counts):
    grids = {(*report(r)[:3], *report(r)[5:]) for r in rows('minimum')}
    for a, b, v, d, ell, eta in sorted(grids):
        ref = edge_reference(a, b, v, d, ell, eta)
        for key in TOTALS:
            columns = collapse((s, collapse((t, None if x is None else x & relevant(key))
                                            for t, x in col)) for s, col in ref)
            for k in COUNTS:
                lines = printed(key, k, a, b, v, eta, view='edges', direction=d, ell=ell)
                for u, col in columns:
                    for w, bits in col:
                        x, y = read(lines, key, k, bits, counts, 2)
                        if (parse(x), parse(y)) != (u, w):
                            raise ValueError('printed edge tile', x, y, u, w)
                if next(lines, None) is not None:
                    raise ValueError('extra tiles', key, k)
                counts['edges'] += 1


def maxima(counts):
    setups = {(*report(r)[:5], F(r['eta'])) for r in rows('minimum')}
    for a, b, v, m, p, eta in sorted(setups):
        combined, seen = advance(a, b, v, m, p, eta)
        for key, k in product(TOTALS, COUNTS):
            lines = printed(key, k, a, b, v, eta, view='advance', edges=(m, p))
            if read(lines, key, k, combined, counts) != ['union']:
                raise ValueError('union')
            values = [scores(key, graph.unpack(bits, k))[:2] for bits in seen]
            largest = max(n for n, _ in values)
            disjoint = scores(key, graph.unpack(combined, k))[1]
            if next(lines) != f'Largest single-report total for saved {k}  {largest}':
                raise ValueError('largest single total', key, k)
            match = re.fullmatch(r'One report attaining the disjoint maximum  (\w+) at (\S+) µm'
                                 r' · (\d+) matches / (\d+) disjoint', next(lines))
            if not match or next(lines, None) is not None:
                raise ValueError('maximum report', key, k)
            d, ell, total, maximum = match.groups()
            bits = proof.answer(a, b, v, m, p, d, F(ell), eta)
            actual = scores(key, graph.unpack(bits, k))[:2]
            if actual != (int(total), int(maximum)) or int(maximum) != disjoint:
                raise ValueError('maximum not met', key, k, actual)
            counts['advance'] += 1


def reader():
    counts = Counter()
    for check in (fixed, ranges, edges, maxima):
        check(counts)
    print(dict(counts))
