from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from urllib.error import HTTPError

from gearmetrics.daily import run
from gearmetrics.repository import load


class DailyTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_partial_then_replay(self):
        class Source:
            def fetch(self, url):
                if 'canon-eos-r6-ii' not in url:
                    return 'unavailable'
                page = Path(__file__).with_name('fixtures') / 'canon-eos-r6-ii.html'
                return page.read_text()

        model = 'Canon EOS R6 Mark II'
        with redirect_stdout(StringIO()):
            from unittest.mock import patch
            with patch('gearmetrics.daily.datetime', wraps=datetime) as clock:
                clock.now.return_value = datetime(2027, 1, 10, tzinfo=timezone.utc)
                self.assertEqual(run(self.root, Source, ['a7-ii', model]), 1)
                self.assertEqual(run(self.root, Source, [model]), 0)
        self.assertEqual(len(load(self.root / 'data/updates.csv')), 1)
        self.assertEqual(len(load(self.root / 'results/observed_panel.csv')), 39)

    def test_rate_limit(self):
        class Blocked:
            def fetch(self, url):
                raise HTTPError(url, 429, 'slow down', {}, None)

        with redirect_stdout(StringIO()):
            self.assertEqual(run(self.root, Blocked), 1)
        log = load(next((self.root / 'logs').glob('*.csv')))
        self.assertEqual([r['status'] for r in log], ['error'] + ['skipped'] * 25)
        self.assertFalse((self.root / 'data/updates.csv').exists())
