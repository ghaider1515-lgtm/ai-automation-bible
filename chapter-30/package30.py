"""Produce a minimal Docker build context without credentials or weights."""
from pathlib import Path
from shutil import copyfile
import sys

DOCKER = """FROM python:3.14-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \\
    && apt-get clean && rm -rf /var/lib/apt/lists/*
COPY gpu.txt /tmp/gpu.txt
RUN python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r /tmp/gpu.txt
WORKDIR /app/chapter-30
COPY prepare.py models.json /app/chapter-17/
COPY serving30.py ask30.py ./
ENV BOOK_MODEL_DIR=/models RANK_TOKEN_FILE=/run/key HF_HOME=/tmp/hf PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["python","serving30.py","--device","cuda"]
"""


def package(dest):
    here = Path(__file__).resolve().parent
    dest.mkdir(mode=0o700,exist_ok=False)
    for folder, names in [(here,("gpu.txt","serving30.py","ask30.py")),
                          (here.parent/"chapter-17",("prepare.py","models.json"))]:
        for file in names:
            copyfile(folder/file,dest/file)
    (dest/"Dockerfile").write_text(DOCKER)


if __name__ == "__main__":
    package(Path(sys.argv[1]))
