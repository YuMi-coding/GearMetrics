"""Offline install, CLI, file integrity and fault-injection checks."""
import hashlib
import json
import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from gearmetrics.collectors.hub import HubCollector, parse
from gearmetrics.collectors.runner import Replay, exclusive, refresh
from gearmetrics.repository import read, workspace, write
from gearmetrics.validation import validate

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
MODEL = "Canon EOS R6 Mark II"
DAY = date(2026, 12, 13)
HTML = (FIXTURES / "canon-eos-r6-ii.html").read_text(encoding="utf8")


class Workflow(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.invoke("init")
        self.ws = self.enterContext(workspace(self.root, True))
        self.updates = self.ws.data / "updates.csv"

    def invoke(self, *commands, expected=0):
        result = subprocess.run(
            [sys.executable, "-m", "gearmetrics", "--workspace", str(self.root), *commands],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def test_v08_byte_regression(self):
        self.invoke("run")
        actual = {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in self.ws.output.glob("*.csv")}
        self.assertEqual(actual, json.loads((HERE / "v08.json").read_text()))

    def test_no_clobber(self):
        self.invoke("init", expected=1)
        self.invoke("validate")

    def test_replay(self):
        args = ("collect","--html-dir",str(FIXTURES),"--as-of",str(DAY),"--model",MODEL)
        self.invoke(*args)
        self.assertFalse(self.updates.exists())
        self.invoke(*args,"--write")
        self.invoke(*args,"--write")
        self.assertEqual(len(read("updates")),1)
        self.invoke("run","panel")
        self.assertIn("2026-12-13", (self.ws.output/"observed_panel.csv").read_text())

    def test_conflict(self):
        refresh(HubCollector(),Replay(FIXTURES),DAY,MODEL,True)
        before = self.updates.read_bytes()
        source = Mock()
        source.fetch.return_value = HTML.replace("1,745","1,710")
        with self.assertRaisesRegex(ValueError,"conflicting"):
            refresh(HubCollector(),source,DAY,MODEL,True)
        self.assertEqual(before,self.updates.read_bytes())

    def test_failed_batch(self):
        collector,transport = Mock(),Mock()
        transport.fetch.side_effect = ["ok",TimeoutError("timeout")]
        with self.assertRaises(TimeoutError):
            refresh(collector,transport,DAY,commit=True)
        self.assertFalse(self.updates.exists())

    def test_reject_bad_pages(self):
        for raw in ["captcha", HTML.replace("$","CAD $"), HTML.replace("BODY","KIT"),
                    HTML.replace("1,745","0"), HTML.replace("Dec 13","Sep 1"),
                    HTML.replace("119 verified","2 verified")]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse(raw,MODEL,"",DAY)

    def test_year_rollover(self):
        row = parse(HTML,MODEL,"",date(2027,1,1))
        self.assertEqual(row["asof"],"2026-12-13")

    def test_duplicate_key(self):
        rows = read("cameras")
        write(self.ws.data/"cameras.csv",rows+rows[:1])
        with self.assertRaisesRegex(ValueError,"duplicate"):
            validate()

    def test_invalid_number(self):
        rows = read("prices")
        rows[0]["usd"] = "nan"
        write(self.ws.data/"prices.csv",rows)
        with self.assertRaisesRegex(ValueError,"invalid usd"):
            validate()

    def test_writer_lock(self):
        with exclusive(self.ws.data), self.assertRaisesRegex(ValueError,"another writer"):
            refresh(HubCollector(),Replay(FIXTURES),DAY,MODEL,True)
        self.assertFalse(self.updates.exists())

    def test_atomic_failure(self):
        dest = self.ws.data / "prices.csv"
        original = dest.read_bytes()
        with self.assertRaises(ValueError):
            write(dest,[{"a":1},{"b":2}])
        self.assertEqual(dest.read_bytes(),original)
