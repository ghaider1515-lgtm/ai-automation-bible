import json
from pathlib import Path
import sys
import unittest

lab = Path(__file__).resolve().parents[1] / "chapter-16"
sys.path.insert(0, str(lab))
import inventory as inv


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((lab / "snapshot.json").read_text())
        self.old = self.rows[0]

    def test_registry(self):
        self.assertEqual(inv.CANDIDATES, [r["repo"] for r in self.rows])
        self.assertEqual(len(set(r["task"] for r in self.rows)), 6)
        for row in self.rows:
            self.assertRegex(row["revision"], r"^[0-9a-f]{40}$")
            for item in row["selected_files"].values():
                self.assertGreater(item["bytes"], 0)
                if item["sha256"]:
                    self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")

    def test_change(self):
        changed = dict(self.old, revision="a"*40, gated="auto")
        self.assertEqual(inv.compare(self.old, changed), ["revision","gated"])
        self.assertRaises(ValueError, inv.compare, self.old, self.rows[1])
        self.assertEqual(inv.compare(self.old, dict(self.old, observed_utc="later")), [])

    def test_extract(self):
        info = {"id": "group/repo", "sha": "1"*40, "siblings":[
            {"rfilename":"README.md","size":10},{"rfilename":"code.py","size":12}]}
        item = inv.summarize(info["id"], info)
        self.assertEqual(list(item["selected_files"]), ["README.md"])
        self.assertIsNone(item["license_tag"])
        self.assertIsNone(item["gated"])
        self.assertRaises(ValueError, inv.summarize, "other/repo", info)
        self.assertRaises(ValueError, inv.summarize, info["id"], dict(info,sha="main"))

    def test_refresh_input(self):
        self.assertRaises(ValueError, inv.metadata, "https://example.invalid")
