import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "chapter-13"))
import speech as s


class VoiceTests(unittest.TestCase):
    def test_tone(self):
        audio, usage = s.collect(s.fixture())
        self.assertEqual(usage, {"total_tokens": 48})
        with wave.open(io.BytesIO(s.wav(audio))) as clip:
            self.assertEqual(clip.getparams()[:4], (1, 2, 24000, 6000))

    def test_abort(self):
        events = list(s.fixture())
        for changed in [events[:-1], events[:1] + events[-1:], events[1:],
                        events[:1] + events, [{"type": "error"}],
                        events[:-1] + [{"type": "response.done",
                            "response": {"id": "r1", "status": "incomplete"}}],
                        events[:-1] + [{"type": "response.done",
                            "response": {"id": "r2", "status": "completed"}}]]:
            self.assertRaises(ValueError, s.collect, changed)

    def test_encoding(self):
        for edit in [{"delta": "?"}, {"delta": "YQ=="}, {"response_id": "r3"}]:
            events = list(s.fixture())
            events[1].update(edit)
            self.assertRaises(ValueError, s.collect, events)
        with patch.object(s, "MAX_BYTES", 100):
            self.assertRaises(ValueError, s.collect, s.fixture())

    def test_preserve_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.wav"
            s.save_new(path, b"original")
            self.assertRaises(FileExistsError, s.save_new, path, b"second")
            self.assertEqual(path.read_bytes(), b"original")

    def test_request(self):
        for message in s.SCRIPTS.values():
            self.assertIn("AI-generated", message)
            response = s.request(message)["response"]
            self.assertEqual(response["output_modalities"], ["audio"])
            self.assertEqual(response["input"][0]["content"][0]["text"], message)
            self.assertEqual(response["audio"]["output"]["format"]["rate"], s.RATE)
