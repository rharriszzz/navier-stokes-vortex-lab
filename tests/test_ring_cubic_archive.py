"""Check R355 against both the ideal map and the R354 observations."""
import unittest
from collections import Counter

from tests.test_ring_grid_archive import (BASE, PITCH, SamplingChecks, bounds, classification,
                                          combine, count_row, key, magnitude, read)


class CubicArchive(SamplingChecks, unittest.TestCase):
    study = 'r355'

    def test_identical_direct_measurement_and_full_cubic_control(self):
        import json
        old = json.loads((BASE/'r354/controls.json').read_text())
        for term in ('geometry', 'direct', 'direct_linear'):
            self.assertEqual(self.controls[term], old[term])
        checks = self.controls['cubic']
        self.assertEqual(len(checks['monomials']), 16)
        for test in checks['monomials']:
            self.assertLess(max(test['lagrange'], test['newton']), 1e-10)
        for row in checks['ellipse']:
            for name in ('net', 'circulation'):
                y = row['expected_'+name]
                for x in [row, *row['unshifted']]:
                    self.assertLess(abs(x[name]-y), 2e-5)
                self.assertLess(abs(row['alt_'+name]-y), 2e-5)

    def verify_gains(self, file, gains, terms, k):
        pair = [{k(r): r for r in read(BASE/study/(file+'.csv'))} for study in ('r354', 'r355')]
        rows = read(BASE/self.study/(gains+'.csv'))
        self.assertEqual(set(map(k, rows)), set(pair[0]))
        self.assertEqual(len(rows), len(pair[1]))
        for row in rows:
            old, new = [g[k(row)] for g in pair]
            for term, name in terms.items():
                first, last = [bounds(r, term) for r in (old, new)]
                self.assertEqual(bounds(row, 'old_'+term), first)
                self.assertEqual(bounds(row, 'new_'+term), last)
                passed = combine(magnitude(first), magnitude(last))
                self.assertEqual(bounds(row, name), passed)
                error = max(passed[0]-passed[1], passed[2]-passed[0])
                self.assertEqual(float(row['error_'+name]), error)
                status = {'positive': 'improved', 'negative': 'degraded', 'unresolved': 'unresolved'}
                self.assertEqual(row['decision_'+name], status[classification(passed[0], error)])
            if file == 'comparison':
                self.assertEqual((old['decision'], new['decision']),
                                 (row['old_decision'], row['new_decision']))
        return rows

    def test_sampling_vs_final(self):
        rows = self.verify_gains('comparison', 'gains', {'change_pct': 'sampling', 'pct': 'final'}, key)
        counts = Counter((r['decision_sampling'], r['decision_final']) for r in rows)
        self.assertEqual(counts[('improved', 'degraded')], 5)
        self.assertEqual(counts[('degraded', 'degraded')], 1)
        self.assertEqual(sum(x['old_decision'] != 'pass' for x in rows), 4)
        self.assertEqual(sum(x['new_decision'] != 'pass' for x in rows), 0)
        self.assertEqual([key(r) for r in rows if r['decision_sampling'] == 'degraded'],
                         [('gap_low', .5, 0., .5)])

    def test_separate_side_changes(self):
        rows = self.verify_gains('rims', 'side_gains', {'change': 'flux', 'loop_pct': 'loop'},
                                 lambda r: (*key(r), r['side']))
        self.assertTrue(all(r['decision_loop'] == 'improved' for r in rows))
        self.assertTrue(all(r['sign_new_loop_pct'] == 'negative' for r in rows))
        self.assertEqual(Counter(r['decision_flux'] for r in rows), {'improved': 58, 'unresolved': 14})

    def test_report(self):
        report = (BASE/'RING_CUBIC.md').read_text()
        rows = read(BASE/self.study/'gains.csv')
        for h in PITCH:
            self.assertIn(count_row(h, self.c), report)
            values = [r for r in rows if float(r['h_mm']) == h]
            counts = [sum(r['decision_'+t] == status for r in values)
                      for t in ('sampling', 'final') for status in ('improved', 'degraded', 'unresolved')]
            self.assertIn(f'| {h:g} | '+' | '.join(map(str, counts))+' |', report)
