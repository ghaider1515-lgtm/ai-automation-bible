# Four inference and deployment exercises

Intermediate, 75 minutes total. Use a laptop, Chapter 12 HTTP basics, Python 3.14 and a browser. Stay inside chapter-18 with the adjacent projects and chapter-15 folders intact. All standard commands are local except for installing packages. No GPU, cloud account or hosted fee required.

## Document classification API and browser app

Allow 30 minutes. Run `python service.py --cold` and open the printed address. The API uses the standard library and a small word-count model fitted to nine local training strings. Figure 18.3 traces the response. Submit the sample invoice, then parcel tracking and mixed evidence. Expect invoice, dispatch and review. The first valid request gets a simulated 502 once, followed by one retry. Every suggestion requires review. Press Ctrl+C to stop.

Run `python check_http.py` for cold startup and rejected bodies. The POST /classify endpoint accepts application/json with only a text field up to 800 characters. Only use synthetic documents. No authentication, persistent queue or production server is included. An address error usually means the server stopped or the port changed. Never bind this demo publicly. Test how a duplicate key or oversized file fails. Extend with an independently labeled evaluation set and measure errors per tray.

## Hosted language-model client and P15 · Image previews

Allow 15 minutes for text and 30 minutes for images. Figure 18.1 shows the hosted path and Figure 18.2 shows one reason to keep a queue. Both tasks use cloud.py with local fixtures by default. Python 3.14 and the macOS ARM64 lock were tested. Use a separate environment. Elsewhere resolve requirements.in against compatible wheels and verify before use.

```sh
# book-start run
python -m pip install --require-hashes -r requirements.txt
python cloud.py chat
python cloud.py image
python check_cloud.py
# book-end run
```

Chat restates a synthetic inspection note as a private draft with a fictional token count. P15 takes a fixed unbranded tray brief, obtains an image object and writes a new private PNG. Expect a 64 by 64 color swatch in fixture-tray.png. It is only a test of the image path. A second run refuses to overwrite the file. Move the old preview to a safe place, or work in a fresh directory. Test serialization with the real SDK and simulated transport through check_cloud.py. Run the two test_hosted.py cases in the main companion suite too.

**Optional live use requires credentials and spending authorization.** Read providers.json. Verify the exact current model and provider mapping, input/output permissions, data path, license and live rates before sending the fixed synthetic request. Check the separate FLUX.1-dev terms and any provider conditions. An authenticated approved project can supply HF_TOKEN privately in the command environment. The switch --live-paid enables one hosted operation on the selected task. The program does not accept browser input for paid requests. Never make that switch a web form field. No automatic application retries. The provider may meter a request even if the file write fails. A 30-second client timeout does not guarantee an end-to-end deadline across the SDK's additional requests. Run in a restricted network environment with approved egress, process-level deadlines and memory limits. Do not log returned image URLs. The pixel size check happens after SDK decoding.

For planning only, a fictional $0.04 per generated image times 25 attempts gives $1.00. Real rates depend on provider and settings. Live image output is named live-tray.png and still requires human approval. Inspect form, count, branding and any generated text. Keep a receipt even for rejections. For a more capable service, add persistent spend reservations, operation identifiers, content checks and a private preview queue.

Both clients run on demand in a private directory. Service errors may mean unavailable provider, missing scope, gated model or exhausted budget. Check current documentation and account state instead of retrying blindly. Clear the token, remove practice previews and discard disposable environments. No cloud resources are created by these practice commands. See solutions.md for the cost challenge.
