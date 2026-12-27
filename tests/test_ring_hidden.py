"""R413. An unreported alignment is held fixed within each explanation."""
from fractions import Fraction as F
from itertools import product
import unittest

from physics_first.ring_anchors import REFERENCES
from physics_first.ring_clearance import Comparison
from physics_first.ring_hidden import (EXAMPLE as D, GRIDS, READOUTS, agreements, grid_pairs, grids, name)
from physics_first.ring_hidden_query import query

NARROW = Comparison(15,23,0,23)
LOWER = Comparison(9,13,0,13)


class GridTests(unittest.TestCase):
    def test_combinations(self):
        self.assertEqual(set(grids(D)), set(GRIDS.values()))
        self.assertEqual(len(grid_pairs(D)), 81)
        self.assertEqual(len(grid_pairs(D, shared=True)), 9)
        self.assertEqual(len(grid_pairs(D, xa=0, xb=0)), 9)
        self.assertEqual(len(grid_pairs(D, xa=0, zb=0, shared=True)), 1)
        self.assertEqual(len(grid_pairs(F(1))), 1)

    def test_each_grid_label(self):
        for label, g in GRIDS.items():
            self.assertEqual(name(g, D), label)
            self.assertEqual(grids(D, g.x.sample(D), g.z.sample(D)), (g,))

    def test_ties(self):
        for z, key in [(F(0),'A'),(F(1,5),'A'),(F(2,5),'C'),(F(3,5),'B')]:
            g, = grids(D,z,z)
            self.assertEqual(name(g,D), key*2)

    def test_same_cell_different_offsets(self):
        pairs = grid_pairs(D, za=0, zb=F(1,5))
        self.assertTrue(any(g==h for g,h in pairs))
        with self.assertRaises(ValueError):
            grid_pairs(D, za=0, zb=F(1,5), shared=True)

    def test_out_of_range(self):
        for d,z in [(F(1),F(1)),(F(5,4),0),(0,0),(D,-D)]:
            with self.assertRaises(ValueError):
                grids(d,z=z)


class Exact(unittest.TestCase):
    def test_narrow_grid_switch(self):
        for ref in REFERENCES:
            valid = agreements(NARROW,GRIDS['AA'],GRIDS['AB'],D,'pairs',ref)
            self.assertEqual(valid, READOUTS if ref in ('none','lower') else ())

    def test_vertical_order_disambiguates_maximum(self):
        for ref in ('none', 'upper'):
            self.assertEqual(agreements(NARROW,GRIDS['AA'],GRIDS['AC'],D,'pairs',ref),
                             ('answer','maximum'))

    def test_both_axes_must_change(self):
        compatible = [(name(a,D),name(b,D)) for a,b in grid_pairs(D)
                      if 'full' in agreements(LOWER,a,b,D,'pairs','none')]
        self.assertEqual(compatible, [('AA','BC')])

    def test_shared_grid(self):
        for p, (a,b), ref in product((NARROW,LOWER), grid_pairs(D,shared=True), REFERENCES):
            self.assertFalse(agreements(p,a,b,D,'pairs',ref))

    def test_tiny_and_boundary(self):
        for d in (F(3,10**40),F(1,2),F(2,3),F(1)):
            for a,b in grid_pairs(d):
                self.assertFalse(agreements(NARROW,a,b,d,'pairs','none'))
        eps = F(1,10**90)
        for d in (F(2,3)+eps,F(3,4),1-eps):
            self.assertEqual(agreements(NARROW,GRIDS['AA'],GRIDS['AB'],d,'pairs','none'), READOUTS)

    def test_exact_projections(self):
        for a,b in grid_pairs(D):
            for p in (NARROW,LOWER,Comparison(3,19,23,0)):
                s = agreements(p,a,b,D,'pairs','none')
                self.assertEqual('full' in s, 'projected' in s)

    def test_reversing_both(self):
        for p in (LOWER,NARROW,Comparison(19,23,0,23)):
            for a,b in grid_pairs(D):
                reverse = Comparison(p.j,p.i,p.l,p.k)
                self.assertEqual(agreements(p,a,b,D,'pairs','none'),
                                 agreements(reverse,a,b,D,'pairs','none'))

    def test_bad_orders(self):
        for p,ref in [('bad','lower'),('original','none'),('pairs','other')]:
            with self.assertRaises(ValueError):
                agreements(NARROW, GRIDS['AA'], GRIDS['AB'], D, p,ref)
        with self.assertRaises(ValueError):
            agreements(NARROW, GRIDS['AA'], GRIDS['AB'], F(1), 'pairs','none')


class Reader(unittest.TestCase):
    def test_order(self):
        text = '\n'.join(query(D, order=13285, xa=0, xb=0))
        self.assertIn('grid combinations 1', text)
        self.assertEqual(text.count('signed steps (0, 2, 0, -1)'), 2)
        self.assertEqual(text.count('(4√3/5, −2√3/5) µm'), 2)

    def test_all_witnesses(self):
        text = '\n'.join(query(D, order=13285, all_grids=True))
        self.assertIn('grid combinations 9',text)
        self.assertEqual(text.count('15 → 23'), 9)
        self.assertEqual(text.count('0 → 23'), 9)

    def test_totals(self):
        for ref, expected in [('none',56), ('lower',30), ('upper',26), ('equal',0), ('span',0)]:
            self.assertIn(f'Conflicting orders {expected} of 29850',
                          query(D, measurement='position', ref=ref, limit=0)[1])

    def test_controls(self):
        self.assertIn('Conflicting orders 0 of 377', query(D, shared=True)[1])
        self.assertIn('Conflicting orders 0 of 49', query(D, problem='original')[1])
        self.assertIn('No signed circulation link',query(D,site=('upper','0'))[1])

    def test_fix_offsets(self):
        self.assertIn('orders 3 of 377', query(D, za=0,zb=F(1,2))[1])
        self.assertIn('orders 0 of 377', query(D, za=0,zb=F(2,5))[1])
        self.assertIn('orders 3 of 377', query(D, za=0,zb=F(2,5),readout='maximum')[1])

    def test_invalid_requests(self):
        for kwargs in [dict(limit=-2),dict(xa=D),dict(order=0),dict(readout='x'),
                       dict(ref='neither'),dict(site=('wide','3/8'))]:
            with self.assertRaises(ValueError):
                query(D, **kwargs)


if __name__ == '__main__':
    unittest.main()
