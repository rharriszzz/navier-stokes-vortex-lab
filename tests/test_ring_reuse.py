"""Exact arithmetic, cancellation, order and simultaneous coordinate choices."""
from collections import defaultdict
from decimal import Decimal, localcontext
from itertools import product
from types import SimpleNamespace
import unittest

from physics_first import ring_contact_check as previous
from physics_first.ring_contact import Record, scaled
from physics_first.ring_reuse import (COORDINATES, contact, length, reported24,
                                      simultaneous, spacing_errors)
from physics_first.ring_reuse_check import Link, analyze, bounds, totals
from physics_first.ring_separation import Projection as P, ZERO


LOCATIONS = (ZERO, P(-1, 0), P(1, 0), P(0, -1), P(0, 1))


def spacing(t):
    f, b = divmod(t, 5)
    return LOCATIONS[f]-LOCATIONS[b]


def record(i, j):
    return Record(i, j, spacing(j)-spacing(i))


class Coordinates(unittest.TestCase):
    def test_exact_reduction_and_display(self):
        for scale in (12, 24):
            with localcontext() as ctx:
                ctx.prec = 70
                root = Decimal(3).sqrt()
                for x, z in product(range(-25, 26), repeat=2):
                    row = length('a', P(x,z), scale)
                    self.assertEqual((row['a_x']*2*scale, row['a_z']*2*scale),
                                     (x*row['a_den'], z*row['a_den']))
                    self.assertEqual(row['a_um'], f'{(x+z*root)/(2*scale):.9f}')
        self.assertEqual(length('h', P(-6,6)), dict(h_x=-1, h_z=1, h_den=4, h_um='0.183012702'))
        self.assertEqual(set(length('h', None).values()), {None})

    def test_distinct_below_display_precision(self):
        x, z = 1, 0
        for _ in range(70):
            x, z = 2*x+3*z, x+2*z
        gap = P(x, -z)
        self.assertGreater(gap, ZERO)
        self.assertEqual(length('h', gap)['h_um'], '0.000000000')
        self.assertEqual(length('h', -gap)['h_um'], '0.000000000')

    def test_zero_and_shared_offsets(self):
        for u, v in product((-1, 0, 1), repeat=2):
            signs = {k:u if k[0]=='u' else v for k in COORDINATES}
            errors = spacing_errors('pairs', signs)
            self.assertEqual(errors, (u-v,)*25)
            for i, j in product(range(25), repeat=2):
                a = record(i, j)
                self.assertEqual(reported24(a, P(1,1), errors), scaled(a.change, 24))
                self.assertEqual(reported24(a, ZERO, errors), scaled(a.change, 24))

    def test_narrow_shared_far_movement(self):
        a, b = record(3,19), record(23,24)
        c = contact('pairs', a, b, 'same')
        self.assertEqual((c.difference, c.weight, c.h12), (P(0,-1), 2, P(0,12)))
        self.assertEqual(dict(c.signs), {'u0':-1, 'u3':1})
        for start, end in product((-1, 0, 1), repeat=2):
            e = spacing_errors('pairs', {**dict(c.signs), 'v3':start, 'v4':end})
            self.assertEqual(c.common24(a,b,e), P(0,-48+12*(start-end)))
        reverse = contact('pairs', a, b, 'both')
        self.assertEqual((reverse.weight, reverse.h12), (6, P(0,20)))
        self.assertEqual(dict(reverse.signs), {'u0':-1, 'u3':1, 'v3':1, 'v4':-1})

    def test_shared_facing_movement(self):
        c = contact('pairs', record(15,23), record(19,24), 'same')
        self.assertEqual((c.difference, c.weight, c.h12), (P(0,1), 2, P(0,12)))
        self.assertEqual(dict(c.signs), {'v0':-1, 'v3':1})

    def test_repeated_reversed_and_rectangle_identity(self):
        a = record(0,5)
        for b, order in [(a, 'same'), (record(5,0), 'both'), (record(1,6), 'same')]:
            c = contact('pairs', a, b, order)
            self.assertEqual((c.weight, c.h12, c.signs), (0, ZERO, ()))
        self.assertEqual(contact('pairs', a, a, 'both').weight, 4)
        tie = contact('pairs', record(0,1), record(0,10), 'same')
        self.assertEqual((tie.weight, tie.h12, tie.signs), (4, ZERO, ()))

    def test_only_original_spacing_is_fixed(self):
        a, b = record(0,1), record(0,5)
        hit = contact('original', a, b, 'same')
        self.assertEqual((hit.weight, hit.h12), (4, P(12,0)))
        signs = dict(hit.signs)
        self.assertEqual(signs, {'u0':-1, 'v0':-1, 'u1':1, 'v1':1})
        errors = spacing_errors('original', signs)
        self.assertEqual((errors[0], errors[1], errors[5]), (0,-2,2))
        self.assertEqual(hit.common24(a,b,errors), ZERO)
        with self.assertRaises(ValueError):
            hit.common24(a,b,spacing_errors('original', {'u1':1, 'v1':1}))
        # When one record is the original itself, merging u0 and v0
        # removes two opposing contributions.
        self.assertEqual(contact('original', record(0,0), record(0,7), 'same').weight, 2)
        self.assertEqual(contact('pairs', record(0,0), record(0,7), 'same').weight, 4)

    def test_all_corners_map_into_previous_box(self):
        for values in product((-1, 1), repeat=10):
            signs = dict(zip(COORDINATES, values, strict=True))
            e = spacing_errors('pairs', signs)
            self.assertTrue(all(e[t] == values[t//5]-values[5+t%5] for t in range(25)))
            self.assertLessEqual(max(map(abs, e)), 2)
            if e[0] == 0:
                self.assertEqual(spacing_errors('original', signs), e)
            else:
                with self.assertRaises(ValueError):
                    spacing_errors('original', signs)

    def test_four_endpoints_and_both_orders(self):
        # Use a small rectangle and one independent position. Include
        # zero changes, repeated tracings and reversed records.
        cells = (0, 1, 5, 6, 12)
        choices = [dict(zip(('u0','u1','u2','v0','v1','v2'), s, strict=True))
                   for s in product((-1,1), repeat=6)]
        errors = [spacing_errors('pairs', e) for e in choices]
        weights = set()
        for i,j,k,l in product(cells, repeat=4):
            a, b = record(i,j), record(k,l)
            for order, sign in [('same',1), ('both',-1)]:
                hit = contact('pairs', a, b, order)
                responses = [e[j]-e[i]-sign*(e[l]-e[k]) for e in errors]
                self.assertEqual((min(responses), max(responses)), (-hit.weight,hit.weight))
                self.assertEqual(scaled(hit.h12, hit.weight), scaled(abs(hit.difference),24))
                self.assertEqual(contact('pairs',record(j,i),record(l,k),order).h12, hit.h12)
                weights.add(hit.weight)
        self.assertEqual(weights, {0,2,4,6,8})

    def test_first_numerical_match_has_only_far_terms(self):
        a,b = record(9,13), record(6,13)
        c = contact('pairs', a,b,'same')
        self.assertEqual((c.weight,c.h12), (2,P(12,12)))
        self.assertEqual(dict(c.signs), {'v1':1,'v4':-1})
        self.assertEqual(c.common24(a,b,spacing_errors('pairs',dict(c.signs))), P(36,36))

    def test_bad_inputs(self):
        a = record(1, 5)
        for p, order in [('original', 'same'), ('original', 'both'), ('pairs', 'far'), ('', 'same')]:
            with self.assertRaises(ValueError):
                contact(p, a, a, order)
        with self.assertRaises(ValueError):
            contact('pairs', a, Record(1,5,ZERO), 'same')
        for e in ({'v5':0}, {'u1':2}, {'u4':True}, {'u3':.5}):
            with self.assertRaises(ValueError):
                spacing_errors('pairs', e)
        with self.assertRaises(ValueError):
            reported24(a, P(1,-1), (0,)*25)
        with self.assertRaises(ValueError):
            length('h', ZERO, 4)


class JointAssignments(unittest.TestCase):
    def setUp(self):
        self.meta = dict(problem='pairs', case='demo', width_mm='0.5')
        self.a = record(0,1)
        self.b = record(12,18)
        self.tables = defaultdict(list)

    def compare(self, b, circulation, banks):
        records = dict(alert={1:self.a}, accurate={2:b})
        prior = defaultdict(list)
        list(previous.analyze(self.meta, records, circulation, banks, prior))
        return list(analyze(self.meta, records, circulation, banks, prior, self.tables, defaultdict(list)))

    def test_order_ties_and_absent_link(self):
        pos, both = self.compare(self.b, {}, [(1,1,set())])
        self.assertEqual(pos[1], P(4,0))
        self.assertEqual(self.tables['thresholds'][0]['position_orders'], 'same both')
        self.assertEqual(len(self.tables['contacts']), 2)
        self.assertEqual((pos[2]['individual'], pos[2]['joint_links']), (1,1))
        self.assertEqual((both[1], both[2]['joint_links']), (None, 0))
        self.assertEqual(list(simultaneous({})), [(frozenset(), {})])
        row = totals(dict(problem='pairs', measurement='combined'), [both[1:]]*10)
        self.assertEqual((row['h_den'], row['first_maps'], row['with_contact']), (None,0,0))

    def test_reverse_all_three_or_none(self):
        flow = {1:SimpleNamespace(alert=1, accurate=2, orientation='both')}
        pos, both = self.compare(record(6,12), flow, [(1,1,{1})])
        self.assertEqual((pos[1], both[1]), (P(4,0), P(6,0)))
        self.assertEqual([r['order'] for r in self.tables['contacts']], ['same','both'])

    def test_independent_assignments_vs_full_products(self):
        # The first three links share one record. The last two are
        # disjoint and need opposing choices on both sections.
        alerts = {i:self.a for i in (1,5,7)}
        accurate = {j:self.b for j in (2,3,4,6,8)}
        records = dict(alert=alerts, accurate=accurate)
        links = {}
        for k, (i,j) in enumerate([(1,2),(1,3),(1,4),(5,6),(7,8)], 1):
            c = contact('pairs', alerts[i], accurate[j], 'same' if k<=3 else 'both')
            links[k] = Link(i, j, k, (c,))
        info = dict(**self.meta, measurement='combined')
        scores = bounds(info, records, links, [(1,1,set(links))], self.tables)
        self.assertEqual(scores, dict(individual=5, separate=3, joint_links=3, joint_disjoint=2,
                                     disjoint_at_max_links=1, links_at_max_disjoint=2))
        self.assertEqual(sum(not r['possible'] for r in self.tables['compatibility']), 6)
        banks = [(1,1,{1,2,4}), (1,2,{3,5})]
        scores = bounds(info, records, links, banks, defaultdict(list))
        self.assertEqual((scores['joint_links'], scores['joint_disjoint']), (2,1))
        with self.assertRaises(ValueError):
            bounds(info, records, links, banks[:1], defaultdict(list))

    def test_mixed_bounds_invalid(self):
        choices = {o:contact('pairs', self.a, record(6,12), o) for o in ('same','both')}
        with self.assertRaises(ValueError):
            list(simultaneous(choices))
