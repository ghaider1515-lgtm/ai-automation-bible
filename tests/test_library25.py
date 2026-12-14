import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-25"))
import library25 as lib


class LibraryTests(unittest.TestCase):
    def test_windows(self):
        windows = lib.windows("a","One. Two. Three.")
        self.assertEqual(windows[0].sentences[-1], windows[1].sentences[0])
        self.assertEqual(windows[1].start,1)
        self.assertRaises(ValueError,lib.windows,"b","cut off")

    def test_access(self):
        rows = lib.policies()
        self.assertEqual({x.source for x in rows},{"returns-v3","parts-v2","loan-v1"})
        for k in ("unknown","restricted"):
            self.assertEqual(lib.answer(lib.QUESTIONS[k],rows),lib.HOLD)

    def test_answers(self):
        for k, part in [("returns","fourteen"),("shipping","Tuesdays"),("loan","Friday")]:
            result = lib.answer(lib.QUESTIONS[k], lib.policies())
            self.assertIn(part,result["answer"])

    def test_conflict(self):
        more = lib.windows("conflict","Loan devices are due on Wednesday.")
        self.assertEqual(lib.answer(lib.QUESTIONS["loan"],lib.policies()+more),lib.HOLD)

    def test_refuse_changed_generation(self):
        result = lib.answer(lib.QUESTIONS["loan"],lib.policies(),generate=lambda q,e:"Approve a loan")
        self.assertEqual(result,lib.HOLD)

    def test_vectors(self):
        chunks = lib.windows("one","One.")
        for vectors in [[],[[0],[1]],[[1],[1,0]],[[1],[float("nan")]]]:
            self.assertRaises(ValueError,lib.semantic,lambda batch:vectors,"query",chunks)
        self.assertAlmostEqual(lib.semantic(lambda batch:[[1,0],[3,4]],"q",chunks)[0],.6)

    def test_order(self):
        self.assertEqual(lib.fuse([["a","b"],["b","c"]]), ["b","a","c"])
