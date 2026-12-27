"""Independent R409 reconstruction from saved positions and inverse display intervals.

Use only the standard library and independent archive readers. No production
arithmetic, rounding routine, interval merger or query reader is imported.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import pairwise, product
from math import gcd
import unittest

from tests.test_ring_clearance_archive import (SCOPES, START, active, directions, movements,
                                                numerators, patterns, pools, scope)
from tests.test_ring_coexist_archive import CASES, tag
from tests.test_ring_components_archive import ENDPOINTS, orders, probes, span
from tests.test_ring_contact_archive import lookup, products
from tests.test_ring_gain_archive import DOCS, ROOT, table
from tests.test_ring_order_archive import ids
from tests.test_ring_reuse_archive import ordered
from tests.test_ring_separation_archive import D, R, classes, coordinates, rebuild

ROOTS = (R, R+1)
CODES = ('facing_a', 'far_a', 'facing_b', 'far_b')


def data(name):
    return table(name, 409)


def linear(row, p):
    """Read both coefficients of a length in the basis 1, √3."""
    return tuple(F(int(row[p+'_'+v]), int(row[p+'_den'])) for v in ('x', 'z'))


def evaluate(pair, root):
    a, b = pair
    return a+b*F(root, D)


def at(row, p, root):
    return evaluate(linear(row, p), root)


def interval(row, root):
    return (at(row, 'lo', root), at(row, 'hi', root), int(row['left']), int(row['right']))


def contains(s, d):
    a, b, l, r = s
    return a < d < b or (a == d and l) or (d == b and r)


def intersection(*pieces):
    lo = max(p[0] for p in pieces)
    hi = min(p[1] for p in pieces)
    left, right = (int(all(contains(p, d) for p in pieces)) for d in (lo, hi))
    if lo < hi or lo == hi and left and right:
        return lo, hi, left, right


def inverse(u, v, odd, root):
    """Solve (u + √3 v)d/2 = odd/20 as two rational coefficients."""
    k = F(odd, 10*(u*u-3*v*v))
    return evaluate((u*k, -v*k), root)


def interval_for_display(u, v, code, root):
    if not u and not v:
        return (F(0), F(1), 1, 1) if code == 0 else None
    lo, hi = sorted(inverse(u, v, 2*code+t, root) for t in (-1, 1))
    take_tie = int(code % 2 == 0)
    return lo, hi, take_tie, take_tie


def scaled_projection(pair, dx, dz, root):
    # Multiply symbolically before substituting a rational bound to retain exact ties.
    a, b = pair
    return evaluate(((a*dx+3*b*dz)/2, (a*dz+b*dx)/2), root)


def codes_and_ties(pair, vectors, root, digits=1):
    projected = [scaled_projection(pair, *v, root) for v in vectors]
    vals = [v*10**digits for v in projected]
    return tuple(map(round, vals)), [k for k, v in enumerate(vals) if v.denominator == 2]


def candidate_id(r):
    return int(r['geometry']), int(r['band'])


@cache
def examples():
    return {int(r['geometry']): n for n, r in orders().items()}


def vectors(t, k):
    a, b = movements(examples()[t], k)
    return a[:2], a[2:], b[:2], b[2:]


def by_key(name):
    result = defaultdict(list)
    for r in data(name):
        result[candidate_id(r)].append(r)
    return result


def control_spans(t, k, root):
    """Build the candidate from component differences and the R408 grid."""
    lo, hi = span(table('bands', 408)[k-1])
    current = (lo, hi, 0, 0)
    a, b, c, e = vectors(t, k)
    for (u, v), (x, z) in [(a, c), (b, e)]:
        if (u, v) != (x, z):
            bound = abs(inverse(u-x, v-z, 2, root))
            current = intersection(current, (F(0), bound, 1, 1))
    return intersection(current, (START, F(1), 0, 1))


def lookup_codes(t, k, root):
    """Intersect the bins for two readings of each side, then the two sides."""
    # A true movement is at most √3. Marking changes it by at most (1+√3)/2.
    # Even the outermost possible code therefore has magnitude less than 40.
    band = (*span(table('bands', 408)[k-1]), 0, 0)
    candidates = []
    a, b, c, e = vectors(t, k)
    for first, second in ((a, c), (b, e)):
        side = []
        for n in range(-40, 41):
            bins = [interval_for_display(*p, n, root) for p in (first, second)]
            if all(bins):
                common = intersection(band, (START, F(1), 0, 1), *bins)
                if common:
                    side.append((n, common))
        candidates.append(side)
    out = set()
    for (i, facing), (j, far) in product(*candidates):
        common = intersection(facing, far)
        if common:
            out.add((i, j, common))
    return out


class Inputs(unittest.TestCase):
    def test_bound_sources(self):
        folder = DOCS/'r409'
        for name, digest in [('PLAN.md', 'ba29c3e421d6b49918202e0ddcfce5a6d83d22301dba54b0ce55dcb59999b5af'),
                             ('inputs.sha256', '4908e058eb164cea10fb4cea3b7d9d6d4263bebe64ab1df9276019fd9d36ffa5')]:
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(), digest)
        items = [s.split() for s in (folder/'inputs.sha256').read_text().splitlines()]
        self.assertEqual((len(items), len({p for h, p in items})), (803, 803))
        for h, p in items:
            self.assertEqual(sha256((ROOT/p).read_bytes()).hexdigest(), h)

    def test_each_order_and_signed_link(self):
        self.assertEqual((len(coordinates()), len(orders()), len(examples())), (250, 31230, 3290))
        for case in CASES:
            signed = rebuild(case)[1]
            todo = set(product(*classes(case), (1, -1) if case[0]=='pairs' else (1,)))
            families = list(products(case, 'combined'))
            for n in pools()[0][case]:
                row = orders()[n]
                i, j, s = ordered(row)
                todo.remove((i, j, s))
                link = str(lookup(case)[i, j]) if signed.get((i, j)) == s else ''
                self.assertEqual(row['circulation_link'], link)
                if link:
                    actual = ['/'.join(p) for p, f in families if f[i] == tuple(s*v for v in f[j])]
                    self.assertTrue(actual)
                    self.assertEqual(actual, row['products'].split())
                else:
                    self.assertFalse(row['products'])
                t = int(row['geometry'])
                self.assertEqual(directions(row), directions(orders()[examples()[t]]))
            self.assertFalse(todo)

    def test_small_image_increments_and_all_other_exclusions(self):
        self.assertTrue(R**2 < 3*D**2 < (R+1)**2)
        expected = {candidate_id(r) for r in data('candidates')}
        self.assertEqual(len(expected), len(data('candidates')))
        for root in ROOTS:
            found = {1: set(), 2: set()}
            for k, column in numerators(root):
                if k in active(F(1)):
                    self.assertGreater(min(column[1:])*12, 24*D//10+D+root)
                lower = max(START, span(table('bands', 408)[k-1])[0])
                cutoff = 2*D*lower.denominator
                for t, gap in enumerate(column[1:], 1):
                    # The left endpoint is open. Test the one potential equality
                    # at a clipped endpoint via the strict tail control above.
                    q = 10*gap*lower.numerator
                    if q < cutoff:
                        found[1].add((t, k))
                    if 10*q < cutoff:
                        found[2].add((t, k))
            self.assertEqual(found, {1: expected, 2: set()})
        for t, k in expected:
            self.assertNotEqual(*patterns()[k])  # excludes equal phases, including both zero

    def test_exact_display_of_all_lengths(self):
        for name in ('candidates', 'windows', 'events', 'summary', 'ranges', 'wide'):
            for r in data(name):
                for p in (k[:-4] for k in r if k.endswith('_den')):
                    x, z, den, text = (r[p+s] for s in ('_x', '_z', '_den', '_um'))
                    if not den:
                        self.assertFalse(x or z or text)
                        continue
                    self.assertGreater(int(den), 0)
                    self.assertEqual(gcd(int(x), int(z), int(den)), 1)
                    self.assertRegex(text, r'^-?\d+\.\d{9}$')
                    for root in ROOTS:
                        self.assertEqual(F(text)*10**9, (at(r, p, root)*10**9+F(1, 2))//1)


class Displays(unittest.TestCase):
    def test_recover_every_event_and_tie(self):
        rows = by_key('events')
        self.assertEqual(set(rows), {candidate_id(r) for r in data('candidates')})
        for r in data('candidates'):
            t, k = candidate_id(r)
            self.assertEqual(int(r['digits']), 1)
            self.assertEqual(len(rows[t, k]), int(r['pieces']))
            axes = tuple((int(r[p+'_minus']), int(r[p+'_plus'])) for p in ('x', 'z'))
            self.assertEqual(axes, patterns()[k])
            self.assertEqual(tuple(tuple(ids(r[v])) for v in ('steps_a', 'steps_b')),
                             movements(examples()[t], k))
            velocities = vectors(t, k)
            for root in ROOTS:
                band = control_spans(t, k, root)
                self.assertEqual(interval(r, root), band)
                a, b, left, right = band
                points = {inverse(x, z, n, root) for x, z in velocities if x or z
                          for n in range(-81, 82, 2)}
                cuts = sorted({a, b} | {x for x in points if a < x < b})
                expected = [(x, x, 1, 1) for x in cuts if contains(band, x)]
                expected += [(x, y, 0, 0) for x, y in pairwise(cuts)]
                self.assertEqual([interval(v, root) for v in rows[t, k]], sorted(expected))
                for v in rows[t, k]:
                    self.assertEqual(v['digits'], '1')
                    sample = tuple((i+j)/2 for i, j in zip(linear(v, 'lo'), linear(v, 'hi')))
                    codes, ties = codes_and_ties(sample, velocities, root)
                    self.assertEqual(codes, tuple(int(v[key]) for key in CODES))
                    self.assertEqual(ties, ids(v['ties']))
                    self.assertEqual(int(v['matched']), int(codes[:2] == codes[2:]))
                    self.assertTrue(all(codes[i] % 2 == 0 for i in ties))

    def test_invert_both_display_intervals(self):
        wins = by_key('windows')
        self.assertEqual([int(r['window']) for r in data('windows')], list(range(1, 45)))
        self.assertTrue(set(wins) <= {candidate_id(r) for r in data('candidates')})
        for r in data('candidates'):
            key = candidate_id(r)
            self.assertEqual(ids(r['windows']), [int(w['window']) for w in wins[key]])
            for root in ROOTS:
                values = [(int(w['facing']), int(w['far']), interval(w, root)) for w in wins[key]]
                calculated = lookup_codes(*key, root)
                self.assertEqual(len(values), len(calculated))
                self.assertEqual(set(values), calculated)

    def test_marked_examples_and_phase_arcs(self):
        for r in data('windows'):
            t, k = candidate_id(r)
            self.assertEqual(r['digits'], '1')
            for root in ROOTS:
                d = at(r, 'sample', root)
                a, b = interval(r, root)[:2]
                self.assertEqual(d, (a+b)/2)
                self.assertGreater(d, F(1, 3))
                x, z = [at(r, p+'_phase', root) for p in ('x', 'z')]
                for axis, p, phi in zip(patterns()[k], ('x', 'z'), (x, z), strict=True):
                    lo, hi = at(r, p+'_lo', root), at(r, p+'_hi', root)
                    self.assertTrue(-d/2 <= lo < hi <= d/2)
                    self.assertEqual(phi, ((lo+hi)/2) % d)
                    knots = {F(0), d, lo % d, hi % d, phi} | {(v+d/2) % d for v in (-1, 0, 1)}
                    for y in probes(sorted(knots)):
                        if y == d:
                            continue
                        i, j, m = raw_marks(d, y)
                        self.assertEqual((j-i, m-j) == axis, lo < y <= hi or lo < y-d <= hi)
                v = raw_vectors(orders()[examples()[t]], d, x, z)
                self.assertEqual(v, vectors(t, k))
                result, ties = codes_and_ties(linear(r, 'sample'), v, root)
                self.assertEqual(result, (int(r['facing']), int(r['far']))*2)

    def test_wide_examples(self):
        self.assertEqual(len(data('wide')), 16)
        for r in data('wide'):
            d, x, z = [F(r[p]) for p in ('delta', 'x_phase', 'z_phase')]
            v = raw_vectors(orders()[22246], d, x, z)
            self.assertEqual(v, vectors(1216, int(r['band'])))
            for root in ROOTS:
                codes, _ = codes_and_ties((d, F(0)), v, root, int(r['digits']))
                self.assertEqual(codes, tuple(int(r[key]) for key in CODES))
                for p, a in zip(('f_a', 'b_a', 'f_b', 'b_b'), v, strict=True):
                    self.assertEqual(at(r, p, root), d*evaluate(a, root)/2)
                self.assertEqual(int(r['matched']), int(codes[:2] == codes[2:]))


@cache
def raw_marks(d, phi):
    # d > 1/3 and phi in [0, d) at all samples here.
    return tuple(min(range(-6, 7), key=lambda i: (abs(v-phi-i*d), -i)) for v in (-1, 0, 1))


def raw_vectors(row, d, x, z):
    xx, zz = raw_marks(d, x), raw_marks(d, z)
    values = []
    for t in directions(row):
        i, j, k, l = coordinates()[tag(row)[1], str(t)]
        values.append((xx[i+1], zz[j+1], xx[k+1], zz[l+1]))
    out = []
    for a, b in ((values[0], values[1]), (values[2], values[3])):
        v = tuple(j-i for i, j in zip(a, b, strict=True))
        out.extend((v[:2], v[2:]))
    return tuple(out)


def group_id(r):
    return *scope(r), int(r['digits'])


class Results(unittest.TestCase):
    def test_matching_orders_and_exclusions(self):
        groups = defaultdict(list)
        for r in data('candidates'):
            groups[int(r['geometry'])].extend(ids(r['windows']))
        expected = {n for n, r in orders().items() if int(r['geometry']) in groups}
        self.assertEqual(len(expected), 96)
        for r in data('orders'):
            n, t = int(r['number']), int(r['geometry'])
            expected.remove(n)
            self.assertEqual(r['digits'], '1')
            for key in ('geometry', 'problem', 'case', 'width_mm', 'alert', 'accurate', 'order',
                        'circulation_link', 'products'):
                self.assertEqual(r[key], orders()[n][key])
            for key in ENDPOINTS:
                self.assertEqual(r[key], table('bounds', 405)[t-1][key])
            self.assertEqual(ids(r['windows']), groups[t])
            self.assertEqual(int(r['matched']), int(bool(groups[t])))
        self.assertFalse(expected)

    def assert_counts(self, r, ns, prefix):
        self.assertEqual(int(r[prefix+'orders']), len(ns))
        self.assertEqual(int(r[prefix+'comparisons']), len({ordered(orders()[n])[:2] for n in ns}))

    def test_summaries_and_all_increment_ranges(self):
        todo = {(*s, digits) for s in SCOPES for digits in (1, 2)}
        wins, ranges = defaultdict(list), defaultdict(list)
        for r in data('windows'):
            wins[int(r['geometry']), int(r['digits'])].append(r)
        for r in data('ranges'):
            ranges[group_id(r)].append(r)
        self.assertTrue(set(ranges) <= todo)
        kept = {(int(r['geometry']), int(r['digits'])) for r in data('candidates')}
        for r in data('summary'):
            key = group_id(r)
            todo.remove(key)
            digits = key[-1]
            all_ns = pools()[0][key[:2]]
            ns = {n for items in pools()[1][key[:3]].values() for n in items}
            self.assert_counts(r, all_ns, 'all_')
            self.assert_counts(r, ns, 'eligible_')
            near = {n for n in ns if (int(orders()[n]['geometry']), digits) in kept}
            found = {n: wins[int(orders()[n]['geometry']), digits] for n in near
                     if wins[int(orders()[n]['geometry']), digits]}
            self.assert_counts(r, near, 'candidate_')
            self.assert_counts(r, found, 'matched_')
            self.assertEqual(int(r['maps']), len({tag(orders()[n])[1] for n in found}))
            self.assertEqual(int(r['windows']), len({w['window'] for items in found.values() for w in items}))
            self.assertEqual(int(r['blocks']), len(ranges[key]))
            self.assertEqual(int(r['equal_phase_orders']), 0)
            if not found:
                self.assertFalse(r['first_den'] or r['attained'] or ranges[key])
                self.assertEqual(r['status'], 'separated' if ns else 'no link')
                continue
            self.assertEqual(r['status'], 'match')
            for root in ROOTS:
                blocks = [interval(b, root) for b in ranges[key]]
                inside = {n: [interval(w, root) for w in ws] for n, ws in found.items()}
                self.assertEqual(at(r, 'first', root), blocks[0][0])
                self.assertEqual(int(r['attained']), blocks[0][2])
                for a, b in pairwise(blocks):
                    self.assertTrue(a[1] < b[0] or a[1] == b[0] and not (a[3] or b[2]))
                edges = {t for spans in inside.values() for s in spans for t in s[:2]}
                edges.update(t for s in blocks for t in s[:2])
                for d in probes(sorted(edges | {F(0), F(1)})):
                    self.assertEqual(any(contains(s, d) for ss in inside.values() for s in ss),
                                     sum(contains(s, d) for s in blocks))
                for i, b in enumerate(ranges[key], 1):
                    self.assertEqual(int(b['block']), i)
                    d = at(b, 'sample', root)
                    self.assertEqual(d, sum(blocks[i-1][:2])/2)
                    here = {n for n, spans in inside.items() if any(contains(s, d) for s in spans)}
                    self.assert_counts(b, here, 'sample_')
                    self.assertIn(int(b['example_order']), here)
        self.assertFalse(todo)

    def test_all_summary_statuses(self):
        self.assertEqual(Counter(r['status'] for r in data('summary')),
                         Counter(match=26, separated=54, **{'no link': 8}))
        self.assertEqual(sum(int(r['matched']) for r in data('events')), 96)
        points = [r for r in data('events') if r['left'] == '1']
        self.assertEqual(len(points), 136)
        self.assertEqual(sum(bool(r['ties']) for r in points), 106)
        self.assertFalse(any(r['lo_um']==r['hi_um'] for r in data('windows')))


if __name__ == '__main__':
    unittest.main()
