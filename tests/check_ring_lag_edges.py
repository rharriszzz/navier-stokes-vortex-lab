"""R431 extended checks. Run each named part in a separate bounded process."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import cache, lru_cache, partial

from physics_first import ring_lag_report_regions as symmetric
from physics_first.ring_lag_edges import clipped, possible
from physics_first.ring_lag_edges_regions import partition, union
from tests import ring_lag_edges_cycles as proof
from tests.check_ring_lag_plan import read_marks
from tests.check_ring_lag_report import choose
from tests.test_ring_hidden_archive import geometry

graph = proof.graph
H, D = proof.H, proof.D
COUNTS = graph.COUNTS
PARTS = dict(ranks=3, sweeps=36, marks=8, unions=2, inverse=28, maxima=14)


def settings(name, part):
    for i, p in enumerate(proof.parameters()):
        if i % PARTS[name] == part:
            yield p


@cache
def decode(bits):
    return None if bits is None else tuple(graph.unpack(bits, k) for k in COUNTS)


def incidence(p, unit, atoms):
    """Independently index the direct rectangles. No endpoint may split a cycle cell."""
    cuts = {F(t, unit) for x in atoms for t in x[:2]}
    supports = {}

    def support(span):
        if span not in supports:
            if span.lo not in cuts or span.hi not in cuts:
                raise ValueError('endpoint inside cycle cell', p, span)
            lo, hi = span.lo*unit, span.hi*unit
            included = []
            for i, x in enumerate(atoms):
                if not lo <= x.lo <= x.hi <= hi:
                    continue
                if x.point and (x.lo == lo and not span.left or x.hi == hi and not span.right):
                    continue
                included.append(i)
            if not included:
                raise ValueError('lost rectangle', p, span)
            x, y = atoms[included[0]], atoms[included[-1]]
            if (x.lo, y.hi, x.point, y.point) != (lo, hi, span.left, span.right):
                raise ValueError('wrong endpoint flag', p, span)
            supports[span] = included
        return supports[span]

    first, second = [0]*len(atoms), [0]*len(atoms)
    filters = dict.fromkeys(graph.OPTIONS, 0)
    flag = 1
    for n, pair in geometry().items():
        for x, y, keys in clipped(pair, *p):
            for i in support(x):
                first[i] |= flag
            for j in support(y):
                second[j] |= flag
            for key in keys:
                filters[key, n] |= flag
            flag <<= 1
    return first, second, tuple(filters.values())


def ranks(part):
    """Compare directed offset pairs, then every arc in circular rank order."""
    counts = Counter()
    for p in settings('ranks', part):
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
                    raise ValueError('ordered cells', p, i, j)
        counts[p[-1]] += 1
        counts['pairs'] += len(atoms)**2
        counts['cells'] += len(atoms)
        counts['contacts'] += sum(x.point for x in atoms)
        for i, j, bits in proof.previous.blocks(atoms):
            if i == j:
                left = right = 0
            left |= first[j]
            right |= second[j]
            if project(left & right) != bits:
                raise ValueError('circular run', p, i, j)
            counts['blocks'] += 1
            counts['split'] += j < i
    print(dict(counts))


def sweeps(part):
    """Check whole numerical reading partitions, including every isolated contact."""
    counts = Counter()
    for p in settings('sweeps', part):
        a, b, v, m, t, d = p
        counts['categories'] += 1
        for eta in proof.radii(p):
            wanted = tuple((x, y, l, r, decode(bits)) for x, y, l, r, bits in proof.sweep(p, eta))
            actual = partition(*p, eta)
            if tuple((*s, mask) for s, mask in actual) != wanted:
                raise ValueError('reading sweep', p, eta, wanted, actual)
            if d != 'unresolved' or m == t:
                tau = m if d == 'negative' else t
                if actual != symmetric.partition(a, b, v, tau, d, eta):
                    raise ValueError('symmetric control', p, eta)
                counts['symmetric'] += 1
            counts['radii'] += 1
            counts['pieces'] += len(wanted)
            counts['points'] += sum(x == y for x, y, *_ in wanted)
            counts['impossible'] += sum(bits is None for *_, bits in wanted)
    print(dict(counts))


def marks(part):
    """Require construction or exclusion for every category, geometry and choice."""
    counts = Counter()
    for p in settings('marks', part):
        a, b, v, m, t, d = p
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
            ell, eta = proof.previous.arc(unit, atoms, start, end)
            item = possible(pair, *p, ell, eta, key)
            if not item or item.ell != ell:
                raise ValueError('missing record', n, key, p, ell, eta)
            read_marks(n, a, b, v, eta, key, 'reading', item)
            x, y = item.marks.a.lag, item.marks.b.lag
            if any((q < -m, q > t) != (d == 'negative', d == 'positive') for q in (x, y)):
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


def unions(part):
    """On the diagonal recover every R429 setting, using absolute marks as reference."""
    counts = Counter()
    for i, p in enumerate(proof.previous.band.reports()):
        if i % PARTS['unions'] != part:
            continue
        expected = proof.previous.band.solve(*p)
        counts['calibrations'] += 1
        for eta in expected.pieces():
            bits = expected.decisions(eta)[5]
            if union(*p, p[-1], eta) != decode(bits):
                raise ValueError('R429 order union', p, eta, bits)
            counts['reports'] += 1
            counts['decisions'] += len(graph.OPTIONS)
            counts['matches'] += bits.bit_count()
    print(dict(counts))


@lru_cache(maxsize=8192)
def direct_terms(rule, direction, unit):
    """Read every direct requirement as a rank. Reject any unrecognized boundary."""
    result = Counter()
    for box, bits in (*rule.terms, *((t, proof.VALID) for t in rule.calibration)):
        x, y = box
        if direction == 'unresolved':
            if not (x.right and y.right and x.hi == y.hi == H):
                raise ValueError('unresolved box', box)
            key = tuple(2*int(t.lo*unit)+int(not t.left) for t in box)
            if any((t.lo*unit).denominator != 1 for t in box):
                raise ValueError('unranked edge', box)
        else:
            if direction == 'positive':
                x, y = y, x
            if not (x.lo == 0 and x.left and not x.right and x.hi > 0
                    and y == (0, H, True, True) and (x.hi*unit).denominator == 1):
                raise ValueError('resolved box', box)
            key = int(x.hi*unit)
        if result[key] & bits:
            raise ValueError('repeated requirement', key, bits)
        result[key] |= bits
    return dict(result)


def inverse(part):
    """Compare every threshold and inclusion flag for every circular endpoint order."""
    from physics_first.ring_lag_edges_inverse import rules

    counts = Counter()
    for i, (a, b, v) in enumerate(proof.prior.triples()):
        if i % PARTS['inverse'] != part:
            continue
        counts['triples'] += 1
        for unit, ell, eta, pieces in proof.arc_orders(a, b, v):
            counts['arcs'] += 1
            counts['empty'] += not pieces
            counts['wrap'] += ell-eta < -H or ell+eta >= H
            for d, wanted in zip(proof.DIRECTIONS, proof.inverse(pieces), strict=True):
                actual = direct_terms(rules(a, b, v, d, ell, eta), d, unit)
                if actual != wanted:
                    raise ValueError('inverse edge requirements', a, b, v, d, ell, eta, wanted, actual)
                counts['reports'] += 1
                counts['requirements'] += sum(bits.bit_count() for bits in wanted.values())
                counts['impossible'] += not wanted
    print(dict(counts))


def maxima(part):
    """Check all three observed partitions and union at asymmetric numerical settings.

    Include every earlier center and bound, one zero edge, both zero,
    two unequal positive lengths and simultaneous tiny allowances.
    """
    from tests.test_ring_lag_report_archive import covered

    counts = Counter()
    tiny = F(1, 10**18)
    for i, (a, b, v) in enumerate(proof.prior.triples()):
        if i % PARTS['maxima'] != part:
            continue
        counts['triples'] += 1
        for m, p in sorted({(0, 0), (v, 0), (0, v), (v/2, 0), (0, v/2),
                            (v/3, 2*v/3), (2*v/3, v/3), (tiny, 2*tiny)}):
            params = [(a, b, v, F(m), F(p), d) for d in proof.DIRECTIONS]
            radii = [tiny] if m == tiny else sorted({t for q in params for t in proof.radii(q)})
            for eta in radii:
                seen = set()
                combined = 0
                for q in params:
                    expected = set()
                    for *_, bits in proof.sweep(q, eta):
                        if bits is not None:
                            expected.add(decode(bits))
                            combined |= bits
                    actual = {s for _, s in partition(*q, eta) if s is not None}
                    if actual != expected:
                        raise ValueError('observed choices', q, eta)
                    seen.update(expected)
                target = union(a, b, v, m, p, eta)
                if target != decode(combined):
                    raise ValueError('advance union', a, b, v, m, p, eta)
                counts['settings'] += 1
                counts['no_single_vector'] += target not in seen
                for j, ids in enumerate(target):
                    if not any(covered(s[j]) == covered(ids) for s in seen):
                        raise ValueError('maximum disjoint', a, b, v, m, p, eta, j)
                    counts['choices'] += 1
                    counts['requires_union'] += all(s[j] != ids for s in seen)
    print(dict(counts))


def main():
    from tests.ring_lag_edges_reader import reader

    modes = dict(reader=reader)
    for f in (ranks, sweeps, marks, unions, inverse, maxima):
        modes.update({f.__name__+str(i): partial(f, i) for i in range(PARTS[f.__name__])})
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('part', choices=modes)
    modes[parser.parse_args().part]()


if __name__ == '__main__':
    main()
