# P19 · Private local desk

Intermediate, 50 minutes after runtime setup. The four activities are a private handbook lookup, an offline email drafter, a content classifier and a loopback service. Start with the entire extracted companion tree, Python 3.14 and synthetic data. No local daemon or credentials are needed for the default run. Use a laptop with Chapter 17's similarity environment and reviewed MiniLM files for semantic mode. The measured machine had 16 GiB shared memory. GPU use is optional. Figures 19.1–19.3 show the boundary, loading and evidence checks.

Run from chapter-19 with the chosen environment interpreter in place of python.

```sh
# book-start demo
python private_desk.py quote "parcel tracking code"
python private_desk.py classify "duplicate invoice charge"
python private_desk.py draft "cracked screen repair"
python check_desk.py
# book-end demo
```

Expect R1, billing, an unsent question about a repair, and five API checks. The last check verifies rejection of a send action. The bundled check uses an ephemeral loopback server. For a persistent practice session run `python private_desk.py serve`, observe the printed port and follow check_desk.py as a client example. POST application/json with only a text string to /quote, /classify or /draft. End the session with Ctrl+C. There is no inbox connection, file upload, send or delete action.

## Semantic mode

Prepare similarity as described in Chapter 17. Use the same model directory and Python environment as that project. Run `python private_desk.py quote "Where can I find my parcel tracking code?" --semantic` and expect R1. Run `python check_offline.py` for three semantic cases with the Python socket connection method replaced by a failure. This test helps identify accidental Python calls. It is not an operating system firewall or a guarantee about other processes. Repeat on an isolated machine for an actual offline deployment. The default keyword matcher and optional MiniLM index both quote source passages. Thresholds in settings.json are teaching values. Test each mode separately.

## Optional local generation

If you choose Ollama, check the installer and version, disable cloud features in the server environment, then follow Chapter 19. The pull below requires internet and disk space. The sample assumes the exact tag is still available and permitted. In interactive chat exit with /bye before inspecting memory.

```sh
# book-start ollama
ollama --version
ollama pull qwen3:0.6b
ollama run qwen3:0.6b
ollama ps
python private_desk.py draft "duplicate charge" --engine ollama
ollama stop qwen3:0.6b
# book-end ollama
```

For LM Studio install a compatible local runtime and model. Choose a local-only server on port 1234. Set the studio entry in settings.json to the exact loaded identifier. If using API authentication set LM_API_TOKEN privately. Then run `python private_desk.py draft "duplicate charge" --engine studio`. The compatible API must support the strict response format. CLI syntax for estimating memory and unloading is below. Substitute the actual key printed by the first command and the loaded identifier for the final command.

```sh
# book-start studio
lms ls
lms load --estimate-only MODEL_KEY
lms load MODEL_KEY --context-length 2048
lms unload LOADED_IDENTIFIER
# book-end studio
```

Neither desktop runtime was installed on the reference machine. Both message formats were tested against synthetic replies. Run `python -m unittest discover -s tests -p test_private.py -v` from the companion root. Connection refused means check which service is running and on what port. A hold can indicate a truncated answer, unsupported schema, unfamiliar labels or competing evidence. Do not remove validation to make a model pass.

## Scope and cleanup

Both servers are for trusted single-user practice only. The in-process server checks host, origin and request shape but has no user authentication. Never expose it on a shared network. The client blocks obvious cloud tag names but cannot establish offline execution from a name. Disable cloud actions, remove unrelated plugins and test with outbound access unavailable. Do not use customer data or private messages in shell history. A restricted service account, document authorization, encrypted storage and a hardened server would be needed before shared use.

No hosted inference charge applies to an offline run. Budget storage, electricity and support time. Stop the Python server, unload the model, close local runtime services, clear temporary credentials and remove disposable data or unused cached files. For an extension add a fourth passage and test competing evidence as in solutions.md. Retain a reviewer for every output.
