"""Stage only reviewed deployable files into a new folder, never any credentials."""
from pathlib import Path
import argparse
import shutil

HERE = Path(__file__).resolve().parent


def stage(target, dest):
    files = {"google":["main.py"],"azure":["function_app.py","host.json"]}[target]
    dest.mkdir(mode=0o700,exist_ok=False)
    for file in files+["common29.py"]:
        shutil.copyfile(HERE/file,dest/file)
    # Extract only the validated pure classifier shared with the AWS exercise.
    source = (HERE.parent/"chapter-28/processor28.py").read_text(encoding="utf-8")
    code = "import re\n\nTRAIN = "+source.split("TRAIN = ",1)[1].split("# book-start",1)[0]
    (dest/"processor28.py").write_text(code,encoding="utf-8")
    shutil.copyfile(HERE/(target+".txt"),dest/"requirements.txt")
    if target == "google":
        (dest/"Procfile").write_text("web: gunicorn --bind :$PORT --workers 1 --threads 4 main:app\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("target",choices=["google","azure"])
    parser.add_argument("dest",type=Path)
    args = parser.parse_args()
    stage(args.target,args.dest)
