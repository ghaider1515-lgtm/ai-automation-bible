# A repair desk with three independent Python projects

Use Python 3.14, a terminal, a local project environment and the HTTP concepts in Chapter 12. No GPU. Run from the companion root. Substitute the environment's Python path for python3 throughout. All commands below stay offline after package installation. Only the optional macOS voice needs a locally installed system voice. All sample content is fictional.

```sh
# book-start setup
python3 -m pip install --require-hashes --only-binary=:all: -r \
  chapter-13/requirements.txt
python3 chapter-13/frontdesk.py route
python3 chapter-13/frontdesk.py lookup
python3 chapter-13/check_sdk.py
# book-end setup
```

In PowerShell put the first command on one line without the backslash. Use a fresh Python 3.14 environment. The lock uses platform markers and was tested on macOS Apple silicon. If your operating system needs additional wheels, resolve requirements.in in a separate environment with a trusted compatible package index, review the differences and regenerate hashes. Do not disable integrity checks on a failing download.

## Route a known request

Intermediate, 20 minutes. Classify the one synthetic request in NOTE and verify the exact question. Follow Figure 13.1's application and model boundary once, with no tool. The real Python SDK passes a schema to a mock transport. Expect status and one synthetic usage record. Only a known fixture matches the test oracle. For extension, create a set of varied inputs and expected spans. Measure how many unsupported classifications reach review. No model performance inference is possible from a mock.

## Look up a part

Intermediate, 30 minutes. Figure 13.1 traces two requests around a single local read. The supplied request asks about a brass washer. An authorized session fixes the ticket. Expect a ready flag, an unsent draft and two usage entries. Keep the tool read-only. As an exercise change the source to false, keep the simulated answer unchanged and flag the contradiction. A model draft always needs checking.

Run both as local commands. check_sdk.py covers bad tool plans, rate limiting, refusal, an unsupported quote and a mocked voice connection. A missing httpx2 package usually means the wrong interpreter or an outdated install. If the dependency lock changes, recheck transport compatibility. Remove the dedicated virtual environment after use. No output files are produced by the two text projects. Each mock run costs zero service dollars. See the chapter for a text pricing example.

## P17 · Text-to-speech assistant

Intermediate, 35 minutes. Turn one of two reviewed messages into a private clip. Figure 13.2 traces the flow from script to local file, with Figure 13.3 showing the gate for a streamed response. Standard-library Python handles the fixture and macOS modes. The optional Realtime client uses websockets. No microphone is involved.

1. Run `python3 chapter-13/speech.py ready`. Expect fixture-ready.wav, a 12,044-byte file containing a 250 ms test tone. The usage value of 48 is invented. Choose hold for the second workflow.
2. On a Mac with a locally installed system voice run `python3 chapter-13/speech.py ready --mode mac`. Expect mac-ready.aiff with spoken disclosure and the selected sentence. This is a local speech engine. It does not test cloud audio. Listen privately at low volume. Compare the recording word for word against the terminal. Never send or publish the clip automatically.
3. Run `python3 -m unittest discover -s tests -p test_voice.py -v` to check stream edits, cancellation, format, bounds and overwrite refusal. Run check_sdk.py for the mocked connection. The fixture requires no credentials.
4. A short or empty system file indicates missing voice resources or a permissions problem. Try the tone fixture. Output exists means choose a clean directory or move the previous clip. A lost stream means hold the job and reconcile usage. Do not repeat a paid call blindly.
5. Deploy locally by running one job in a private folder per approved preview. Allow only authorized scripts, apply a spend cap externally and check storage permissions. Review voice terms before distribution. Remove generated previews after review. Retain only a minimal job receipt under the applicable retention policy.

**Costs.** No hosted usage for the local modes. For planning only, assume a fictional blended voice charge of $0.02 per preview. Fifty attempts at that rate would cost $1.00. Actual OpenAI billing depends on the model, modality and metering categories. Verify current rates before choosing paid mode. For an extension store a separate receipt recording script version, terminal status, size and whether a human checked the words. Do the challenge in solutions.md.

## Optional paid path for all three projects

Never use real customer content here. Inspect models.json, verify the project has the intended models, review current rates and access rules and obtain explicit budget authorization. Only then provide OPENAI_API_KEY through a private process environment. No environment file is loaded. Text tasks require the extra flag `--live-paid`. Voice requires `--mode live-paid`. The voice path requests a single response with up to 512 output tokens, writes a private WAV only after completion, and makes no automatic retry. It requires the locked client packages. The text tasks make at most one or two SDK calls with retries disabled. The SDK calls and WebSocket path were tested using mocks only. Remove the key from the session after use. Never commit credentials, recordings or transcripts.
