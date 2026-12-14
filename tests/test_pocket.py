from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-31"))
from backend31 import predict


class PocketTests(unittest.TestCase):
    def test_routes(self):
        for code,route in zip("ABC",("delivery","repair","review")):
            self.assertEqual(predict(('{"sample":"%s"}'%code).encode()),{"sample":code,"route":route})

    def test_scope(self):
        for raw in (b'{"sample":"D"}',b'{"sample":"A","text":"secret"}',
                    b'{"sample":"B","sample":"A"}',b'{"sample":true}',b'[]'):
            self.assertRaises(ValueError,predict,raw)
