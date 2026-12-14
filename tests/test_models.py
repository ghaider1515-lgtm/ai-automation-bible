import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

lab = Path(__file__).resolve().parents[1] / "chapter-17"
sys.path.insert(0, str(lab))
import prepare
import run as demos


class ModelTests(unittest.TestCase):
    def test_inventory(self):
        entries = json.loads((lab / "repositories.json").read_text())
        self.assertEqual(len(entries), 8)
        for key, repo in entries.items():
            self.assertEqual(prepare.MODELS[key]["repo"], repo)
            path = prepare.folder(key)
            self.assertEqual(path.name, prepare.MODELS[key]["revision"])
            weights = prepare.MODELS[key]["files"]["model.safetensors"]
            self.assertLess(weights["size"], 500_000_000)
            self.assertRegex(weights["sha256"], r"^[a-f0-9]{64}$")

    def test_manifest_rejects_code(self):
        with patch.dict(prepare.MODELS["answer"]["files"], {"model.py": {}}):
            self.assertRaises(ValueError, prepare.folder, "answer")
        with patch.dict(prepare.MODELS["image"], {"gated": True}):
            self.assertRaises(ValueError, prepare.folder, "image")

    def test_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            filename = Path(tmp) / "dummy"
            filename.write_bytes(b"test")
            record = {"size":4, "sha256":hashlib.sha256(b"test").hexdigest(),
                      "git_blob":hashlib.sha1(b"blob 4\0test", usedforsecurity=False).hexdigest()}
            prepare.verify(filename, record)
            prepare.verify(filename, dict(record, sha256=None))
            filename.write_bytes(b"edit")
            self.assertRaises(ValueError, prepare.verify, filename, record)
            filename.write_bytes(b"short")
            self.assertRaises(ValueError, prepare.verify, filename, record)

    def test_timer(self):
        order = []
        with patch.object(demos, "perf_counter", side_effect=(1, 1.25)):
            _, ms = demos.measure(lambda:order.append("run"),lambda:order.append("sync"))
        self.assertEqual(order, ["sync", "run", "sync"])
        self.assertEqual(ms, 250)

    def test_redirect_guard(self):
        for url in ["https://example.invalid/", "http://huggingface.co/", "file:///tmp/"]:
            self.assertRaises(ValueError, prepare.HubRedirect().redirect_request,
                              None, None, 302, None, None, url)
