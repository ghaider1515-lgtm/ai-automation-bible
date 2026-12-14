# Command cards

Run only the card you need, from the unpacked companion root unless stated otherwise. The first two cards assume a POSIX shell. Do not paste all cards into one session. No remote publishing or hosted inference is required. The Docker and Ollama commands require locally installed tools. The Git cards refer to a separate scratch project containing only a file named notes.md. Never stage keys or private records.

## Create an isolated Python interpreter

```sh
# book-start env
python3 -m venv .practice
source .practice/bin/activate
python --version
# book-end env
```

## Check an installation

```sh
# book-start check
python -m pip check
python -m unittest discover -s tests -p test_parts.py
# book-end check
```

## Check the HTTP contract

```sh
# book-start http
python chapter-12/dispatch.py
python chapter-12/check_http.py
# book-end http
```

## Inspect a proposed change

```sh
# book-start gitnew
git init
git status --short
git add -- notes.md
git diff --cached
# book-end gitnew
```

## Review existing local history

```sh
# book-start githistory
git log -3 --oneline
git diff -- notes.md
# book-end githistory
```

## Check Compose configuration in chapter-38

```sh
# book-start dockercheck
docker compose config --quiet
docker compose ps
# book-end dockercheck
```

## Inspect recent worker events in chapter-38

```sh
# book-start dockerlog
docker compose logs --tail 20 worker
# book-end dockerlog
```

## Inspect the local Hub cache

```sh
# book-start hub
hf cache list
hf download --help
# book-end hub
```

## Review the packaged model inventory

```sh
# book-start metadata
python chapter-16/inventory.py
python chapter-17/prepare.py --help
# book-end metadata
```

## Compare installed and running Ollama models

```sh
# book-start ollama
ollama ls
ollama ps
# book-end ollama
```

## Try a prompt contract

```sh
# book-start prompt
python chapter-05/prompts.py 01
python chapter-05/prompts.py 11
# book-end prompt
```

## Estimate the cost of work and the buyer's benefit

```sh
# book-start costing
python cost-calculator/estimate.py
python chapter-40/business40.py
# book-end costing
```
