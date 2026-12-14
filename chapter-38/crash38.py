"""Terminate only a dedicated test child after claim. Work in a temporary folder."""
from contextlib import closing
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from ops38 import HERE, shop

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"practice37.sqlite"
        shop.init(path)
        with closing(shop.connect(path)) as db:
            shop.submit(db,"cedar","request1","TR-4")
            with db:
                db.execute("UPDATE jobs SET created=created-65")
        cmd = [sys.executable,str(HERE/"ops38.py")]
        check = subprocess.run(cmd+["check"],cwd=tmp,capture_output=True,text=True)
        assert check.returncode == 2
        print(check.stdout.strip())
        child = """import sys,time
sys.path.insert(0,sys.argv[1])
import shop37 as s
db = s.connect('practice37.sqlite')
assert s.claim(db,int(time.time()),seconds=2)
print('claimed',flush=True)
time.sleep(8)"""
        with subprocess.Popen([sys.executable,"-c",child,str(shop.HERE)],cwd=tmp,
                              stdout=subprocess.PIPE,text=True) as proc:
            assert proc.stdout.readline().strip() == "claimed"
            proc.terminate()
            proc.wait(timeout=5)
        with subprocess.Popen(cmd+["worker"],cwd=tmp,stdout=subprocess.PIPE,
                              text=True) as worker:
            try:
                for attempt in range(50):
                    with closing(shop.connect(path)) as db:
                        if shop.lookup(db,"cedar","request1")["state"] == "done":
                            assert shop.invoice(db,"cedar")["used"] == 1
                            break
                    time.sleep(.15)
                else:
                    raise RuntimeError("recovery missing")
            finally:
                worker.terminate()
                log,_ = worker.communicate(timeout=5)
        print(log.strip())
        result = subprocess.run(cmd+["check"],cwd=tmp,capture_output=True,text=True,check=True)
        assert json.loads(result.stdout)["attempts"] == 2
        print(result.stdout.strip())
