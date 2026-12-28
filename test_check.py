import json
import subprocess
import sys
import unittest
from demo import root, run
from scripts.check import compare, parse


class DriftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reports, cls.fixed = run()

    def test_cli(self):
        for project, ids in (("parcel", ["show","pick"]), ("count", ["total","legacy"])):
            folder = root / project
            self.assertEqual(self.reports[project], json.loads((folder / "observed.json").read_text()))
            proc = subprocess.run([sys.executable, root.parent / "scripts/check.py",
                                   folder / "README.md", folder / "observed.json"], capture_output=True)
            self.assertEqual(proc.returncode, 1)
            result = json.loads(proc.stdout)
            self.assertEqual(result["checked"], 3)
            self.assertEqual([row["id"] for row in result["findings"]], ids)

    def test_selector(self):
        self.assertEqual(self.reports["parcel"]["pick"]["exit"], 1)
        self.assertEqual(self.fixed["stdout"], "P42\n")
        self.assertEqual(self.fixed["exit"], 0)

    def test_repaired_guide(self):
        guide = (root / "parcel/README.md").read_text()
        updated = guide.replace('"id"', '"tracking_id"').replace("pick.py id", "pick.py tracking_id")
        self.assertFalse(compare(updated, dict(self.reports["parcel"], pick=self.fixed))["findings"])

    def test_streams(self):
        result = compare((root / "count/README.md").read_text(), self.reports["count"])
        self.assertEqual(result["findings"][1]["changes"]["exit"], [0, 2])
        self.assertEqual(set(result["findings"][1]["changes"]), {"stdout","stderr","exit"})

    def test_newlines(self):
        guide = "```example x\n$ tool\nhello\n[stderr]\nwarn\n[exit 3]\n```"
        row = dict(command="tool", stdout="hello\r\n", stderr="warn\n", exit=3)
        self.assertFalse(compare(guide, {"x":row})["findings"])
        row["stdout"] = "hello \n"
        self.assertTrue(compare(guide, {"x":row})["findings"])

    def test_invalid(self):
        guide = (root / "count/README.md").read_text()
        for bad in (guide + guide, "nothing", guide.rstrip()[:-3]):
            with self.assertRaises(ValueError):
                parse(bad)
        with self.assertRaises(ValueError):
            compare(guide, {})

    def test_wrong_command(self):
        rows = dict(self.reports["count"], plain=dict(self.reports["count"]["plain"], command="wrong"))
        with self.assertRaises(ValueError):
            compare((root / "count/README.md").read_text(), rows)
