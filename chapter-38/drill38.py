"""Bounded SQLite load exercise, abandoned lease and restore rehearsal."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import math
from pathlib import Path
import statistics
import tempfile
import time
import ops38 as ops

s = ops.shop


def exercise(path, n=120):
    s.init(path)
    with closing(s.connect(path)) as db:
        with db:
            db.execute("UPDATE plans SET cap=? WHERE tenant='birch'",(n,))
        def send(i):
            start = time.perf_counter()
            with closing(s.connect(path)) as conn:
                s.submit(conn,"birch",f"synthetic-{i}","TR-4")
            return (time.perf_counter()-start)*1000
        with ThreadPoolExecutor(max_workers=6) as pool:
            durations = sorted(pool.map(send, range(n)))
        now = int(time.time())
        lost = s.claim(db,now-31)
        first = ops.tick(db)
        assert first["recovered"] == 1
        assert not s.finish(db,lost,"done",{"stale":True})
        while ops.tick(db)["event"] != "idle":
            pass
        result = ops.snapshot(db,int(time.time()))
        assert result["counts"]["done"] == n and result["attempts"] == n+1
        assert s.invoice(db,"birch")["used"] == n
        backup = path.with_suffix(".copy")
        ops.backup(db,backup)
        with closing(s.connect(backup)) as restored:
            assert ops.snapshot(restored,result["sampled"]) == result
        return {"submissions":n,"clients":6,"p50_ms":round(statistics.median(durations),2),
                "p95_ms":round(durations[math.ceil(n*.95)-1],2),
                "attempts":result["attempts"],"restored":True}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(exercise(Path(tmp)/"drill.sqlite")))
