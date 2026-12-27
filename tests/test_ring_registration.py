"""Reference shifts, repeated endpoints, exact supports and joint assignments."""
from dataclasses import replace
from decimal import Decimal, localcontext
from itertools import combinations, product
import unittest

from physics_first.ring_contact import scaled
from physics_first.ring_movements import Assignment
from physics_first.ring_registration import (Contact, Recording, contact, coordinates,
                                             divide, length96)
from physics_first.ring_registration_check import Link, levels, overview
from physics_first.ring_registration_joint import Solution, check, conflicts, solve, witness
from physics_first.ring_separation import Projection as P, ZERO
from tests.test_ring_reuse import record


def pair(i, j, k, l, orientation='same'):
    return contact('pairs', record(i,j), record(k,l), orientation)


def original(i, j):
    return contact('original', record(0,i), record(0,j), 'same')


class Reference(unittest.TestCase):
    def test_narrow_four_endpoints(self):
        c = pair(17,21,0,23)
        self.assertEqual(c.h12, P(8,0))
        self.assertEqual(c.row, ((0,1),(17,-1),(21,1),(23,-1)))
        self.assertEqual((c.residual96, c.g96), (P(-64,96), P(-16,24)))
        result = c.witness('pairs')
        self.assertEqual([i for i,a in enumerate(result.shifts96) if a == c.g96], [17,23])
        self.assertEqual([i for i,a in enumerate(result.shifts96) if a == -c.g96], [0,21])
        self.assertEqual(result.read96(record(17,21)), (P(0,144), P(-96,-48)))
        with self.assertRaises(ValueError):
            result.check('pairs', c.h12, c.g96-P(1,0))

    def test_known_original_can_move(self):
        c = original(2,18)
        self.assertEqual((c.h12, c.weight, c.g96), (P(6,0), 2, P(24,48)))
        self.assertEqual(c.row, ((2,1),(18,-1)))
        r = c.witness('original')
        self.assertEqual(r.point.errors[0], r.point.errors[5])
        self.assertEqual(r.point.errors[0], P(6,0))
        a, b = record(0,2), record(0,18)
        before = c.common96(a,b,r)
        for x in (c.g96, -c.g96, P(3,0)):
            alt = replace(r, shifts96=(x,*r.shifts96[1:]))
            alt.check('original', c.h12, c.g96)
            self.assertEqual(c.common96(a,b,alt), tuple(v-x for v in before))

    def test_common_shift_and_spacing_for_all_records(self):
        p = Assignment(tuple(P(i,1-i) for i in range(10)))
        shifts = tuple(P(3-i,2*i) for i in range(25))
        r = Recording(p, shifts)
        alt = Recording(p, tuple(a-P(4,9) for a in shifts))
        base = Recording(p,(ZERO,)*25)
        for i,j in product(range(25), repeat=2):
            rec = record(i,j)
            f,b = r.read96(rec)
            self.assertEqual((f,b), alt.read96(rec))
            x,y = base.read96(rec)
            self.assertEqual(f-b, x-y)
            self.assertEqual(r.read96(record(j,i)), (-f,-b))

    def test_shared_tracing_can_cancel_or_reinforce(self):
        a = pair(0,1,0,10)
        b = pair(0,1,0,10,'both')
        self.assertEqual((a.row,a.weight), (((1,1),(10,-1)),2))
        self.assertEqual((b.row,b.weight), (((0,-2),(1,1),(10,1)),4))
        self.assertEqual(replace(b, orientation='same'), pair(0,1,10,0))
        for t in range(25):
            for s, o in ((1,'same'),(-1,'both')):
                c = pair(11,19,t,23,o)
                ids = {11,19,t,23}
                values = []
                for signs in product((-1,1), repeat=len(ids)):
                    e = dict(zip(ids, signs, strict=True))
                    values.append(e[19]-e[11]-s*(e[23]-e[t]))
                self.assertEqual((min(values),max(values)), (-c.weight,c.weight))

    def test_common_translation_and_minimum_span(self):
        # Removing the midpoint of the two extreme reference positions
        # preserves every difference, even when no tracing is at zero.
        offsets = [P(2*i-6, 4*(i%4)) for i in range(25)]
        lo,hi = min(offsets),max(offsets)
        center = divide(hi-(-lo),2)
        centered = [x-center for x in offsets]
        self.assertEqual(-min(centered),max(centered))
        self.assertEqual(scaled(max(centered),2),hi-lo)
        for a,b in product(range(25),repeat=2):
            self.assertEqual(offsets[b]-offsets[a],centered[b]-centered[a])

    def test_zero_spacing_with_nonzero_shift(self):
        a = pair(0,6,0,12)
        self.assertEqual((a.h12,a.g96), (ZERO,P(96,0)))
        b = pair(0,6,6,0,'both')
        self.assertEqual((b.weight,b.h12,b.g96), (0,ZERO,ZERO))
        c = pair(13,17,12,23,'both')
        self.assertEqual((c.h12,c.g96), (P(12,0),ZERO))

    def test_origin_and_order_refusals(self):
        for a,b,s in [(record(0,1),record(0,1),'both'), (record(1,2),record(0,2),'same'),
                      (record(0,0),record(0,1),'same')]:
            with self.assertRaises(ValueError):
                contact('original',a,b,s)
        with self.assertRaises(ValueError):
            pair(0,1,0,2,'far')
        with self.assertRaises(ValueError):
            coordinates('original', P(2,0), {'v0':1})
        with self.assertRaises(ValueError):
            Recording(Assignment((ZERO,)*10), (ZERO,)*24).check('pairs',ZERO,ZERO)
        with self.assertRaises(ValueError):
            divide(P(1,0),2)

    def test_rounding_and_order(self):
        with localcontext() as ctx:
            ctx.prec = 80
            for x,z in product((-20,0,1,81,823543), repeat=2):
                result = length96('g', P(x,z))
                value = (Decimal(x) + Decimal(z)*Decimal(3).sqrt())/192
                self.assertEqual(result['g_um'], format(value, '.9f'))
                self.assertEqual(P(x,z).sign, (value > 0)-(value < 0))
        self.assertTrue(all(v is None for v in length96('g', None).values()))


class SharedSystems(unittest.TestCase):
    def test_shared_terms_require_more_than_individual_bounds(self):
        rows = tuple(pair(11,19,t,23,'both') for t in (0,6,12))
        self.assertEqual([r.g96 for r in rows], [ZERO,P(24,0),P(24,0)])
        for size in (1,2,3):
            for group in combinations(rows,size):
                signs, blocked = conflicts(group)
                self.assertFalse(blocked)
                answer, assignment = witness('pairs', group, signs)
                expect = max(c.g96 for c in group) if size == 1 else (
                    P(48,0) if rows[0] in group and size == 2 else P(96,0))
                self.assertEqual(answer.g96, expect)
                for r in group:
                    r.common96(record(11,19), record((0,6,12)[rows.index(r)],23), assignment)

    def test_known_original_sign_conflicts(self):
        rows = (original(14,6), original(14,18), original(16,12), original(16,24))
        for i,j in combinations(range(4),2):
            group = rows[i],rows[j]
            signs, blocked = conflicts(group)
            if i//2 != j//2:
                self.assertEqual(len(blocked),2)
            else:
                self.assertFalse(blocked)
                result, point = witness('original',group,signs)
                self.assertEqual(result.g96, max(c.g96 for c in group))
                self.assertTrue(any(ZERO < abs(v) < result.g96 for v in point.shifts96))

    def test_substitution_and_lower_bound_are_both_required(self):
        rows = (pair(11,19,6,23,'both'), pair(11,19,12,23,'both'))
        good = solve(rows)
        check(rows,good)
        for bad in (replace(good, weights=(0,0)), replace(good, shifts96=(ZERO,)*25),
                    replace(good, g96=scaled(good.g96,2)), replace(good, weights=(1,0))):
            with self.assertRaises(ValueError):
                check(rows,bad)

    def test_joint_bounds_by_range_for_small_systems(self):
        # All equations equate one tracing with another. All shifted
        # readings must meet at one point inside every interval.
        values = (P(-8,4),P(0,6),ZERO,P(8,-4),P(4,4))
        for y in product(values, repeat=3):
            rows = tuple(Contact('same',ZERO,(),((0,1),(i,-1)),r) for i,r in enumerate(y,1))
            sol = solve(rows)
            check(rows,sol)
            lo,hi = min(ZERO,*y),max(ZERO,*y)
            self.assertEqual(scaled(sol.g96,2),hi-lo)

    def test_unsupported_overlap_and_all_zero(self):
        rows = tuple(Contact('same',ZERO,(),((i,1),(i+1,-1)),P(4,0)) for i in range(3))
        with self.assertRaises(ValueError):
            solve(rows)
        zero = tuple(replace(c, residual96=ZERO) for c in rows)
        self.assertEqual(solve(zero), Solution(ZERO,(ZERO,)*25,(0,)*3))

    def test_distinct_recovery_objectives(self):
        c = pair(13,17,12,23,'both')
        links = {i:Link(i,j,None,(c,)) for i,j in enumerate((1,1,1,2,3),1)}
        scores = [(ZERO,0,0,0),(ZERO,1,1,1),(P(2,0),2,2,24),(P(3,0),3,1,7)]
        table = {'levels':[]}
        curve = levels({},links,scores,table)
        result = overview(curve)
        self.assertEqual(result['first_joint_links'], 1)
        self.assertEqual(result['prior_joint_disjoint'], 2)
        self.assertEqual(result['prior_joint_links'], 3)
        self.assertEqual(result['recover_links_den'],64)
        self.assertEqual(result['recover_disjoint_den'],96)
        self.assertEqual(table['levels'][-1]['links_mask'],7)
        self.assertEqual(table['levels'][-1]['disjoint_mask'],24)
