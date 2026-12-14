#!/bin/sh
# Optional desktop lab. Requires a running Docker Engine and a reviewed image tag.
set -eu
: "${N8N_TAG:?Set N8N_TAG to a verified release tag before running this script}"
docker volume create bench_n8n_lesson
docker run --rm -it --name bench-n8n-lesson \
  -p 127.0.0.1:5678:5678 \
  -e GENERIC_TIMEZONE=Asia/Dubai -e TZ=Asia/Dubai \
  -e N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true \
  -v bench_n8n_lesson:/home/node/.n8n \
  "n8nio/n8n:${N8N_TAG}"
