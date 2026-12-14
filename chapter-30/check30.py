"""Start an ephemeral server, exercise actual local HTTP and clean up on exit."""
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time
from ask30 import ask,SAMPLE


def check():
    with tempfile.TemporaryDirectory() as d:
        token = secrets.token_hex(32)
        path = Path(d)/"token"
        path.write_text(token)
        path.chmod(0o600)
        with socket.socket() as s:
            s.bind(("127.0.0.1",0))
            port = s.getsockname()[1]
        args = [sys.executable,str(Path(__file__).with_name("serving30.py")),
                "--device","cpu","--port",str(port)]
        proc = subprocess.Popen(args,env=dict(os.environ,RANK_TOKEN_FILE=str(path)))
        try:
            for _ in range(240):
                if proc.poll() is not None:
                    raise RuntimeError("service stopped")
                try:
                    status, _ = ask("invalid",b"{}",port)
                    assert status == 401
                    break
                except ConnectionRefusedError:
                    time.sleep(0.25)
            else:
                raise TimeoutError("startup")
            for body, code in [(b"{}",400),(b"x"*4097,413),(json.dumps(SAMPLE).encode(),200)]:
                status,data = ask(token,body,port)
                assert status == code, status
                print(status,data)
            assert data["order"] == [1,0]
            print("Unauthorized request rejected, invalid requests rejected, real CPU ranking passed.")
        finally:
            if os.name == "posix":
                proc.send_signal(signal.SIGINT)
            else:
                proc.terminate()
            proc.wait(timeout=10)


if __name__ == "__main__":
    check()
