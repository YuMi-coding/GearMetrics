from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from gearmetrics.analysis.diagnose import coverage, run, vifs
from gearmetrics.repository import load, workspace


class Diagnostics(TestCase):
    def test_analytic_vif(self):
        rows = [dict(x=x, y=y, z=1) for x, y in [(0, 0), (1, 0), (2, 1)]]
        a, b, c = vifs(rows, ('x', 'y', 'z'))
        self.assertAlmostEqual(a['vif'], 4)
        self.assertAlmostEqual(b['vif'], 4)
        self.assertEqual(c['status'], 'constant')
        for r in rows:
            r['z'] = 1 + 2*r['x']
        a, b, c = vifs(rows, ('x', 'y', 'z'))
        self.assertEqual(a['status'], 'dependent')
        self.assertEqual(c['status'], 'dependent')
        self.assertAlmostEqual(b['vif'], 4)

    def test_window_boundary(self):
        rows = [dict(model='x', asof=d, window_days=w) for d, w in
                [('2026-02-01', 30), ('2026-01-02', 90), ('2026-02-02', 90)]]
        item, = coverage(rows)
        self.assertEqual(item['nonoverlap_pairs'], 1)
        self.assertEqual(item['window_changes'], 2)
        with self.assertRaises(ValueError):
            list(coverage(rows + rows[:1]))

    def test_frozen(self):
        with TemporaryDirectory() as tmp, workspace(Path(tmp)) as ws:
            run()
            panel = load(ws.output / 'panel_coverage.csv')
            self.assertEqual(sum(int(r['snapshots']) for r in panel), 38)
            self.assertEqual(sum(int(r['nonoverlap_pairs']) for r in panel), 0)
            scores = load(ws.output / 'line_comparison.csv')
            self.assertEqual(len(scores), 16)
            wide, = [r for r in scores if r['sample'] == 'extended' and r['terms'] == 'wide']
            self.assertEqual(wide['lines_improved'], '18')
            self.assertAlmostEqual(float(wide['line_mae_pp']), 4.72002, places=4)
