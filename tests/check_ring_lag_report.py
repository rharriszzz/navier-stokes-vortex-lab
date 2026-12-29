"""R430 extended checks. Run each part in a separate bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import cache, partial

from physics_first.ring_lag_arc import bands as earlier
from physics_first.ring_lag_report import Interval, bands, clipped
from physics_first.ring_lag_report_regions import partition, union
from tests import ring_lag_report_cycles as proof
from tests.test_ring_hidden_archive import geometry

graph = proof.graph
D, H = proof.D, proof.H
NUMBERS, COUNTS = graph.NUMBERS, graph.COUNTS


def incidence(p, unit, atoms):
    """Represent the direct rectangles on the independently derived cut ranks.

    Check every endpoint exactly, including excluded contacts. A rectangle
    that changes inside a cycle cell would invalidate this comparison.
    """
    indices = {}
    first, second = [0]*len(atoms), [0]*len(atoms)
    tests = dict.fromkeys(graph.OPTIONS, 0)
    cuts = {F(t, unit) for x in atoms for t in (x.lo, x.hi)}

    def indices_in(span):
        if span not in indices:
            if span.lo not in cuts or span.hi not in cuts:
                raise ValueError('new cut inside a cell', p, span)
            lo, hi = span.lo*unit, span.hi*unit
            cells = []
            for i, cell in enumerate(atoms):
                if cell.lo < lo or cell.hi > hi:
                    continue
                if cell.point and (cell.lo == lo and not span.left or cell.hi == hi and not span.right):
                    continue
                cells.append(i)
            if not cells:
                raise ValueError('lost direct interval', p, span)
            x, y = atoms[cells[0]], atoms[cells[-1]]
            if (lo, hi, span.left, span.right) != (x.lo, y.hi, x.point, y.point):
                raise ValueError('wrong contact', p, span)
            indices[span] = cells
        return indices[span]

    flag = 1
    for n, pair in geometry().items():
        for x, y, keys in clipped(pair, *p):
            for i in indices_in(x):
                first[i] |= flag
            for j in indices_in(y):
                second[j] |= flag
            for key in keys:
                tests[key, n] |= flag
            flag <<= 1
    return first, second, list(tests.values())


def ranks():
    """Test every ordered cell pair and all closed arcs, using only their cell runs."""
    counts = Counter()
    seen = set()
    for p in proof.parameters():
        unit, atoms = proof.cells(*p)
        first, second, filters = incidence(p, unit, atoms)
        packed = {0: 0}

        def project(active):
            if active not in packed:
                packed[active] = sum(1 << i for i, mask in enumerate(filters) if mask & active)
            return packed[active]

        for i, x in enumerate(atoms):
            for j, y in enumerate(atoms):
                if project(first[i] & second[j]) != graph.pack(x.first & y.second):
                    raise ValueError('ordered offset cells', p, i, j)
        size = len(atoms)
        counts['categories'] += 1
        counts['ordered_pairs'] += size**2
        counts['cells'] += size
        for start, end, bits in proof.blocks(atoms):
            if start == end:
                left = right = 0
            left |= first[end]
            right |= second[end]
            if project(left & right) != bits:
                raise ValueError('circular block', p, start, end)
            seen.add((p[-1], bits))
            counts['blocks'] += 1
            counts['split'] += end < start
    counts['profiles'] = len(seen)
    print(dict(counts))


def unions(part):
    """Recover R429 for every earlier cut and open piece, before counting edges."""
    counts = Counter()
    for i, p in enumerate(proof.band.reports()):
        if i % 2 != part:
            continue
        expected = proof.band.solve(*p)
        counts['calibrations'] += 1
        for radius in expected.pieces():
            bits = expected.decisions(radius)[5]
            actual = union(*p, radius)
            if actual != tuple(graph.unpack(bits, key) for key in COUNTS):
                raise ValueError('R429 order union', p, radius, bits, actual)
            counts['reports'] += 1
            counts['decisions'] += len(graph.OPTIONS)
            counts['matches'] += bits.bit_count()
    print(dict(counts))


@cache
def decode(bits):
    return None if bits is None else tuple(graph.unpack(bits, key) for key in COUNTS)


def sweeps(part):
    """At every numeric rank representative compare all reading partitions.

    Check each radius at which translated cuts meet or pass the seam and
    one intervening value. The rank proof is independent of these spacings.
    """
    counts = Counter()
    for i, p in enumerate(proof.parameters()):
        if i % 10 != part:
            continue
        counts['categories'] += 1
        for eta in proof.radii(p):
            wanted = tuple((x, y, l, r, decode(m)) for x, y, l, r, m in proof.sweep(p, eta))
            got = tuple((*span, m) for span, m in partition(*p, eta))
            if got != wanted:
                raise ValueError('reading partition', p, eta, got, wanted)
            counts['radii'] += 1
            counts['pieces'] += len(got)
            counts['points'] += sum(x == y for x, y, *_ in wanted)
            counts['impossible'] += sum(m is None for *_, m in wanted)
    print(dict(counts))


def arcs():
    """At τ = ν = h, compare the entire reading sets with R426."""
    counts = Counter()
    for a, b in proof.prior.centers():
        p = a, b, H, H, 'unresolved'
        counts['centers'] += 1
        for eta in proof.radii(p):
            counts['radii'] += 1
            for n, pair in geometry().items():
                for key in COUNTS:
                    reference = earlier(pair, a, b, eta, key)
                    actual = bands(pair, *p, eta, key)
                    if tuple(Interval(*t, False) for t in reference) != actual:
                        raise ValueError('R426 arc', p, eta, n, key, reference, actual)
                    counts['sets'] += 1
                    counts['intervals'] += len(actual)
    print(dict(counts))


def choose(atoms):
    """Choose difficult arcs for construction, preferring a forced split or two lags.

    A decision using both pieces of a split run cannot be made on the
    prefix or the suffix separately. A decision with no diagonal bit
    cannot be made with one common true offset anywhere in that run.
    """
    size = len(atoms)
    prefixes = []
    suffixes = []
    x = y = u = v = 0
    for a, b in zip(atoms, reversed(atoms), strict=True):
        x, y = x | a.first, y | a.second
        u, v = u | b.first, v | b.second
        prefixes.append(graph.pack(x & y))
        suffixes.append(graph.pack(u & v))
    found = [0]*3
    samples = {}
    for start, end, bits in proof.blocks(atoms):
        if start == end:
            diagonal = 0
        diagonal |= graph.pack(atoms[end].first & atoms[end].second)
        combined = bits & ~(prefixes[end] | suffixes[size-1-start]) if end < start else 0
        for level, mask in enumerate((bits, bits & ~diagonal, combined)):
            new = mask & ~found[level]
            if new:
                found[level] |= new
                while new:
                    bit = new & -new
                    samples[bit] = start, end, level
                    new -= bit
    if found[0] != prefixes[-1] or found[2] & ~found[1]:
        raise ValueError('missing construction target')
    return samples


def marks(part):
    """At every category rank verify one construction per attainable match or full exclusion."""
    from physics_first.ring_lag_report import possible
    from tests.check_ring_lag_plan import read_marks

    counts = Counter()
    for i, p in enumerate(proof.parameters()):
        if i % 4 != part:
            continue
        a, b, v, t, d = p
        unit, atoms = proof.cells(*p)
        samples = choose(atoms)
        counts['categories'] += 1
        for j, (key, n) in enumerate(graph.OPTIONS):
            pair = geometry()[n]
            if 1 << j not in samples:
                if possible(pair, *p, 0, H, key):
                    raise ValueError('full-radius exclusion', n, key, p)
                counts['absent'] += 1
                continue
            start, end, level = samples[1 << j]
            ell, eta = proof.arc(unit, atoms, start, end)
            item = possible(pair, *p, ell, eta, key)
            if not item or item[1] != ell:
                raise ValueError('missing record', n, key, p, ell, eta)
            read_marks(n, a, b, v, eta, key, 'reading', item)
            x, y = item.marks.a.lag, item.marks.b.lag
            if any((q < -t, q > t) != (d == 'negative', d == 'positive') for q in (x, y)):
                raise ValueError('category', n, key, p, item)
            if level and x == y:
                raise ValueError('false diagonal', n, key, p, item)
            if level == 2 and (x-ell+H)//D == (y-ell+H)//D:
                raise ValueError('false split', n, key, p, item)
            counts['constructed'] += 1
            counts['forced_distinct'] += level > 0
            counts['forced_split'] += level == 2
            counts['opposite_signs'] += x*y < 0
    print(dict(counts))


def reader():
    """Check every profile against all scopes, including IDs and every saved choice."""
    from physics_first.ring_lag_report_query import query
    from tests.test_ring_alignment_archive import scope
    from tests.test_ring_arrows_archive import eligible
    from tests.test_ring_lag_archive import selected
    from tests.test_ring_lag_report_archive import report, rows

    @cache
    def order_ids(key, m):
        return ' '.join(map(str, sorted(selected(key, m)))) or 'none'

    counts = Counter()
    profiles = {r['profile']: report(r) for r in rows('minimum') if r['report'] == 'profile'}
    for row in rows('by_map'):
        key = scope(row)
        problem, site, measurement, horizontal = key
        where = None if site[0] == 'all' else (site[0], F(site[1]))
        p = profiles[row['profile']]
        a, b, v, t, d, ell, eta = p
        bits = proof.answer(*p)
        for k in COUNTS:
            lines = query(a, b, v, t, eta, d, ell, k, horizontal, problem, measurement, where,
                          limit=0, ids=True)
            if not lines[0].endswith(f'eligible orders {len(eligible(*key[:3]))}'):
                raise ValueError('reader eligibility', key, lines)
            if lines[7] != d or F(lines[8].split(' | ')[0]) != ell:
                raise ValueError('wrong reading', p, lines)
            data = lines[8].split(' | ')[1:]
            counts['queries'] += 1
            if row['least'] == 'no link':
                if data != ['no signed circulation link'] or any('order IDs' in s for s in lines):
                    raise ValueError('reader missing link', key, lines)
                counts['missing'] += 1
                continue
            ids = order_ids(key, graph.unpack(bits, k))
            status = 'separated' if ids == 'none' else 'match'
            if (data != [*(row[c] for c in COUNTS), row['least'], status]
                    or lines[9] != '  saved order IDs '+ids):
                raise ValueError('reader counts or IDs', p, k, key, row, lines)
            counts[status] += 1
    print(dict(counts), flush=True)
    ranges()


def ranges():
    """Read printed endpoints back as fractions and verify each ID list on each piece."""
    from physics_first.ring_lag_report_query import query
    from tests.test_ring_lag_archive import known
    from tests.test_ring_lag_report_archive import report, rows

    def parse(text):
        if text.startswith('{') and text.endswith('}'):
            x = F(text[1:-1])
            return x, x, True, True
        if text[0] not in '[(' or text[-1] not in ')]':
            raise ValueError('interval', text)
        u, v = map(F, text[1:-1].split(', '))
        return u, v, text[0] == '[', text[-1] == ']'

    counts = Counter()
    scans = {}
    for row in rows('minimum'):
        a, b, v, t, d, _, eta = report(row)
        scans[row['scan']] = (a, b, v, t, d, eta)
    identities = {int(r['geometry']): tuple(map(int, r['order_ids'].split())) for r in rows('geometry')}
    for a, b, v, t, d, eta in scans.values():
        spans = proof.sweep((a, b, v, t, d), eta)
        for mode, alignment, pool in (('position', 'hidden', set(NUMBERS)),
                                      ('position', 'known', known()), ('combined', 'hidden', {1425}),
                                      ('combined', 'known', {1425})):
            allowed = sum(1 << i for i, (_, n) in enumerate(graph.OPTIONS) if n in pool)
            ref = []
            for lo, hi, l, r, bits in spans:
                m = None if bits is None else bits & allowed
                if ref and ref[-1][-1] == m:
                    lo, _, l, _, _ = ref.pop()
                ref.append((lo, hi, l, r, m))
            for k in COUNTS:
                lines = iter(query(a, b, v, t, eta, d, choice=k, measurement=mode,
                                   horizontal=alignment, ranges=True, ids=True)[8:])
                counts['tables'] += 1
                for lo, hi, l, r, m in ref:
                    text, data = next(lines).split(' | ', 1)
                    if parse(text) != (lo, hi, l, r):
                        raise ValueError('reader interval', text, lo, hi, l, r)
                    counts['pieces'] += 1
                    if m is None:
                        if data != 'impossible calibration':
                            raise ValueError('calibration', text, data)
                        counts['impossible'] += 1
                        continue
                    hits = graph.unpack(m, k)
                    if mode == 'combined':
                        ids = [13285, 16435, 19375] if hits else []
                    else:
                        ids = sorted(i for n in hits for i in identities[n])
                    if next(lines) != '  saved order IDs '+(' '.join(map(str, ids)) or 'none'):
                        raise ValueError('reader interval IDs', text, data, m)
                    least = next((c for key, c in zip(COUNTS, '0124', strict=True)
                                  if not graph.unpack(m, key)), 'fail')
                    if data.split(' | ')[-2:] != [least, 'match' if hits else 'separated']:
                        raise ValueError('reader interval minimum', text, data, m)
                if next(lines, None) is not None:
                    raise ValueError('extra reader ranges')
    print(dict(counts))


def maxima():
    """Check that one actual report can retain all tagged accurate vertices.

    At every earlier triple use all critical radii for exact sign and
    unrestricted direction. Also try two simultaneous tiny allowances.
    Each count choice may use a different observed report.
    """
    from tests.test_ring_lag_report_archive import covered

    counts = Counter()
    tiny = F(1, 10**18)
    for a, b, v in proof.prior.triples():
        counts['triples'] += 1
        for t in sorted({F(0), tiny, v}):
            reference = proof.band.solve(a, b, v, t)
            for eta in ((tiny,) if t == tiny else reference.pieces()):
                all_orders = reference.decisions(eta)[5]
                expected = decode(all_orders)
                seen = {m for d in proof.DIRECTIONS for _, m in partition(a, b, v, t, d, eta)
                        if m is not None}
                counts['settings'] += 1
                for j, target in enumerate(expected):
                    union_ids = set().union(*(m[j] for m in seen))
                    if union_ids != set(target):
                        raise ValueError('union of observed reports', a, b, v, t, eta, j)
                    if not any(covered(m[j]) == covered(target) for m in seen):
                        raise ValueError('disjoint maximum', a, b, v, t, eta, j)
                    counts['choices'] += 1
                    counts['requires_union'] += all(m[j] != target for m in seen)
                counts['no_single_vector'] += expected not in seen
    print(dict(counts))


if __name__ == '__main__':
    modes = dict(ranks=ranks, arcs=arcs, unions0=partial(unions, 0), unions1=partial(unions, 1),
                 reader=reader, maxima=maxima)
    modes.update({f'marks{i}': partial(marks, i) for i in range(4)})
    modes.update({f'sweeps{i}': partial(sweeps, i) for i in range(10)})
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=modes)
    modes[parser.parse_args().part]()
