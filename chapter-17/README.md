# Eight local inference tasks

Use an isolated Python environment, an editor, a terminal and the file and model review skills from Chapters 11 and 16. Chapter 17, Figures 17.1–17.3, follows the request from local input through preprocessing, model and decoded output. Run in chapter-17. Review models.json, repositories.json and the source cards before any transfer. Weight files are not distributed. Do not send personal material. Each invocation loads one checkpoint and exits. No hosted inference or account is involved.

## Install for CPU use

The tested machine used Apple silicon, 16 GiB shared memory, Python 3.14.11 and two PyTorch CPU threads. For a similar setup, use the tested macOS ARM64 lock. These commands assume an empty new environment.

```sh
# book-start install
python3.14 -m venv .venv
.venv/bin/python -m pip install --require-hashes \
  --only-binary=:all: -r requirements-macos-arm64.txt
.venv/bin/python prepare.py similarity
# book-end install
```

Linux and Windows users should create a separate environment, then use the PyTorch selector [261] for a matching CPU or GPU wheel. Use the environment interpreter with `-m pip install -r requirements.in` after installing matching PyTorch. Compare versions against the tested lock, resolve and review a new platform lock, and rerun tests. Use `.\.venv\Scripts\python.exe` in PowerShell. Other platforms and accelerators have not been validated. The CPU examples require no CUDA libraries. Allow space for the runtime, package cache, selected files and temporary writes. The eight sets of files together are 2,139,460,375 bytes. You need only the set for a chosen task.

## P18 · Find related text

Intermediate, about 35 minutes plus download time. Objective is to rank two possible answers to a parcel query and inspect the scores. Use the environment interpreter in place of python in the following commands. Review the printed size and full hash. The second command is the explicit public download step. The final command verifies the files and runs offline.

```sh
# book-start rank
python prepare.py similarity
python prepare.py similarity --download
python run.py similarity
# book-end rank
```

Expect Track my shipment to score above Replace the screen. Exact numbers may vary. The local MiniLM encoder returns three vectors. The script normalizes and compares them, keeping the input sentences as result keys. Extension exercise: add a related but contradictory passage and test whether a high similarity actually answers the question. Use a unique passage ID instead of sentence text with repeated passages.

## P16 · Transcribe a short synthetic recording

Intermediate, about 40 minutes plus download time. Use the same runtime, a 16 kHz mono 16-bit PCM WAV and the English Whisper checkpoint. Use a synthetic or authorized recording only. For a Mac, run the Chapter 13 speech command in a clean private directory, then convert its mac-ready.aiff with afconvert as shown. Put the converted file beside this exercise. Elsewhere export the same spoken script from an authorized local speech tool using those audio settings. The Chapter 13 tone is unsuitable.

```sh
# book-start speech
afconvert -f WAVE -d LEI16@16000 mac-ready.aiff speech.wav
python prepare.py speech
python prepare.py speech --download
python run.py speech --wav speech.wav
# book-end speech
```

Compare the draft with “This is an AI-generated voice. Your part is ready for review.” The recorded example was 3.76 seconds. Fail on any missing disclosure or changed action word. The program rejects unsupported audio, very quiet clips, truncation and durations outside 0.1 to 20 seconds. It does not verify consent. Add a second script with critical digits and score them separately. Do not move a real order based on a transcript alone.

## Run the other tasks

Use the same three-command pattern as P18, substituting the task name throughout. Keep the task key unchanged in the related files. A different model revision needs a new reviewed manifest and fresh tests. BOOK_MODEL_DIR optionally sets the private model cache directory. Default is .models here.

|Task|Local sample|Observed result and check|
|---|---|---|
|summary|Two sentences about a seal and a spare part|The generated summary confused the objects. Hold.|
|sentiment|Two short reviews|Positive then negative. Inspect both labels.|
|entities|Maya visited London on Tuesday.|Person and location spans. Check offsets.|
|answer|Where is the spare part?|drawer seven. Compare with the source.|
|generate|Ask for one short question|The output also included a preamble. Check instruction compliance.|
|image|Synthetic stripes|Three labels. No known class, so withhold a decision.|

The default CPU run separates setup, first call and repeat. Use --device mps or --device cuda only on a compatible machine with a matching runtime. Run one model at a time. Do not infer throughput or a hardware minimum from two measurements. The measured setup excludes package installation, download, digest verification and the initial imports of torch and transformers.

## Test, deploy and clean up

From the companion root, `python3 -m unittest discover -s tests -p test_models.py -v` checks the manifest, digest failures, redirects and time boundaries offline without installing PyTorch. From chapter-17 use `python check_local.py similarity` or `python check_local.py speech --wav speech.wav` after installation and preparation. Both checks require the matching local files. The speech check expects the exact practice script. See solutions.md.

Stop on a digest mismatch. Compare the repository revision and trusted metadata, then quarantine the affected cache entry. Never work around a gate, load remote repository code, disable TLS verification or silently accept pickle files. A connection error in prepare.py means inspect network, rate limits and source availability. Transfers do not retry automatically. Verified files can be reused when you rerun the command. A missing model during run.py means the interpreter cannot see the prepared folder. Check BOOK_MODEL_DIR. If device memory runs short, stop other jobs and reduce batch size or use CPU. The current Whisper library emits a generation configuration deprecation warning. The NER checkpoint has unused pooler weights. The T5 log notes distinct shared and output weights. Preserve and examine diagnostics on upgrade.

Both projects deploy locally as one-shot commands. Review outputs privately. Treat transcripts, caches and derived vectors as data requiring access control. Local operation has no hosted request charge. Network transfer, electricity and storage depend on your equipment. After testing, remove your private recordings and the chosen model's subfolder from the dedicated cache. Discard the environment when finished. Keep the reviewed manifest to recreate the setup.
