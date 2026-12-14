"""Test the two prepared projects using one CPU checkpoint per run."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument("task", choices=["similarity","speech"])
parser.add_argument("--wav", type=Path)
args = parser.parse_args()
cmd = [sys.executable, str(Path(__file__).with_name("run.py")), args.task]
if args.task == "speech":
    if not args.wav:
        parser.error("speech requires --wav")
    cmd.extend(["--wav", str(args.wav)])
response = json.loads(subprocess.check_output(cmd, timeout=180))
output = response["result"]
if args.task == "speech":
    passed = output == "This is an AI-generated voice. Your part is ready for review."
else:
    passed = output["Track my shipment."] > output["Replace the screen."]
if not passed:
    raise SystemExit("Mismatch. Review the input and result.")
print(args.task, "passed")
