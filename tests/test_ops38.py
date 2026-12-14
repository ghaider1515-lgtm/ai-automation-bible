from contextlib import closing
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-38"))
import ops38 as o
s = o.shop


def timeout(_):
    raise TimeoutError


class Ops(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"test.sqlite"
        s.init(self.path)
        self.db = s.connect(self.path)
        self.addCleanup(self.db.close)
        s.submit(self.db,"birch","request1","TR-4")
        with self.db:
            self.db.execute("UPDATE jobs SET created=100")

    def tick(self, now, provider=s.local):
        return o.tick(self.db,provider,lambda:now,lambda a,b:0)

    def test_lease(self):
        old = s.claim(self.db,100)
        self.assertEqual(self.tick(129)["event"],"idle")
        self.assertFalse(s.finish(self.db,old,"done",{},now=130))
        self.assertEqual(self.tick(130)["recovered"],1)
        self.assertFalse(s.finish(self.db,old,"dead",now=130))
        self.assertEqual(s.invoice(self.db,"birch")["used"],1)

    def test_dead(self):
        self.assertEqual(self.tick(100,timeout)["event"],"retry")
        self.assertEqual(self.tick(101)["event"],"idle")
        self.assertEqual(self.tick(102,timeout)["event"],"retry")
        self.assertEqual(self.tick(106,timeout)["event"],"dead")
        self.assertEqual(self.tick(110)["event"],"idle")
        result = o.snapshot(self.db,200)
        self.assertEqual(result["alerts"],["inspect dead jobs"])
        self.assertEqual(result["attempts"],3)

    def test_timeout_success(self):
        first = self.tick(100,timeout)
        second = self.tick(104)
        self.assertEqual(second["event"],"done")
        self.assertEqual(first["trace"],second["trace"])
        for word in ["birch","request1","parcel"]:
            self.assertNotIn(word,json.dumps(first))

    def test_crash_limit(self):
        for now in [100,130,160]:
            o.recover(self.db,now)
            self.assertIsNotNone(s.claim(self.db,now))
        self.assertEqual(self.tick(190)["event"],"idle")
        self.assertEqual(o.snapshot(self.db,200)["counts"]["dead"],1)

    def test_snapshot(self):
        self.assertFalse(o.snapshot(self.db,159)["alerts"])
        self.assertEqual(o.snapshot(self.db,160)["alerts"],["old work"])
        dest = self.path.with_suffix(".copy")
        o.backup(self.db,dest)
        self.tick(161)
        with closing(s.connect(dest)) as saved:
            self.assertEqual(o.snapshot(saved,165)["counts"]["queued"],1)
        with self.assertRaises(FileExistsError):
            o.backup(self.db,dest)

    def test_quality(self):
        for message,label in [("parcel tracking","shipping"),
                              ("duplicate charge","billing"),
                              ("screen replacement","repair"),
                              ("invoice screen","review"),("hello","review")]:
            self.assertEqual(s.local(message),label)
