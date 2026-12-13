from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from gearmetrics.analysis.design import cohorts, inputs
from gearmetrics.analysis.stability import interval, predict, ridge, run
from gearmetrics.repository import load, workspace


class Stability(TestCase):
    def test_closed_form(self):
        # Centered x is ±1. The constant column drops out, slope is 2/(2+2).
        self.assertEqual(ridge([[0, 5], [2, 5]], [1, 3], [[1, 0], [3, 100]], 2), [2, 3])
        self.assertEqual(ridge([[1], [1]], [1, 3], [[2]], 1), [2])
        with self.assertRaises(ValueError):
            ridge([[0]], [1], [[2]], 0)

    def test_no_holdout_leakage(self):
        rows = cohorts(*inputs())['extended']
        before = predict(rows, 'hinge', 'wide', 1)
        for row in rows:
            if row['line'] == 'a7':
                row['actual'] *= 2
        after = predict(rows, 'hinge', 'wide', 1)
        self.assertEqual(before['a7-iii'], after['a7-iii'])

    def test_fixed_pairs(self):
        self.assertEqual(interval([-2, -2, -2]), (-2, -2))

    def test_output(self):
        with TemporaryDirectory() as tmp, workspace(Path(tmp)) as ws:
            run()
            rows = load(ws.output / 'wide_stability.csv')
            self.assertEqual(len(rows), 33)
            self.assertAlmostEqual(float(rows[0]['delta_pp']), -1.2315182, places=5)
            self.assertEqual(len(load(ws.output / 'heldout_residuals.csv')), 133)
