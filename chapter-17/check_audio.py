"""Run with the Chapter 17 ML interpreter. Uses no model files."""
from pathlib import Path
import tempfile
import unittest
import wave
from run import audio


class InputTests(unittest.TestCase):
    def test_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "clip.wav"
            for hz, length, signal in [(8000, 2000, 30), (16000, 200, 50),
                                       (16000, 2000, 0), (16000, 320001, 50),
                                       (16000, 2000, 60)]:
                with wave.open(str(path), "wb") as f:
                    f.setparams((1,2,hz,0,"NONE","not compressed"))
                    f.writeframes(bytes([signal,0])*length)
                if signal == 60:
                    self.assertEqual(len(audio(path)), 2000)
                    path.write_bytes(path.read_bytes()[:-2])
                self.assertRaises(ValueError, audio, path)


if __name__ == "__main__":
    unittest.main()
