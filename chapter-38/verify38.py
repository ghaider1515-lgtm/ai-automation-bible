"""Local CI entry point. Run in the Chapter 37 environment before packaging."""
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
for test in ("test_shop37.py","test_ops38.py"):
    subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-p",test],
                   cwd=root,check=True)
for script in ("chapter-37/check_api.py","chapter-38/crash38.py","chapter-38/drill38.py"):
    subprocess.run([sys.executable,script],cwd=root,check=True)
