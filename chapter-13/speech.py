"""P17. Generate a private audio preview. Never play, send or publish it."""
import argparse
import base64
import io
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import wave
from urllib.parse import urlencode

MODELS = json.loads(Path(__file__).with_name("models.json").read_text())
SCRIPTS = {
    "ready": "This is an AI-generated voice. Your part is ready for review.",
    "hold": "This is an AI-generated voice. A technician will review your request."
}
RATE = 24000
MAX_BYTES = 2 * RATE * 20


def request(script):
    return {"type": "response.create", "response": {
        "conversation": "none", "output_modalities": ["audio"],
        "instructions": "Read the supplied script exactly once. Add no words.",
        "input": [{"type": "message", "role": "user",
                   "content": [{"type": "input_text", "text": script}]}],
        "audio": {"output": {"format": {"type": "audio/pcm", "rate": RATE},
                             "voice": MODELS["speaker"]}},
        "max_output_tokens": 512}}


def fixture():
    """A 250 ms alignment tone, deliberately not speech."""
    samples = [int(3500 * math.sin(2 * math.pi * 440 * i / RATE))
               for i in range(RATE // 4)]
    pcm = struct.pack("<6000h", *samples)
    yield {"type": "response.created", "response": {"id": "r1"}}
    for chunk in (pcm[:6000], pcm[6000:]):
        yield {"type": "response.output_audio.delta", "response_id": "r1",
               "delta": base64.b64encode(chunk).decode()}
    yield {"type": "response.done", "response": {
        "status": "completed", "id": "r1", "usage": {"total_tokens": 48}}}


# book-start collect
def collect(events):
    pcm = bytearray()
    current = None
    for event in events:
        kind = event["type"]
        if kind == "response.created":
            if current:
                raise ValueError("second response")
            current = event["response"]["id"]
        elif kind == "response.output_audio.delta":
            if not current or current != event["response_id"]:
                raise ValueError("unexpected stream")
            chunk = base64.b64decode(event["delta"], validate=True)
            pcm.extend(chunk)
            if len(pcm) > MAX_BYTES:
                raise ValueError("audio too long")
        elif kind == "error":
            raise ValueError("voice error")
        elif kind == "response.done":
            final = event["response"]
            if not current or current != final["id"]:
                raise ValueError("wrong completion")
            if final["status"] != "completed" or not pcm:
                raise ValueError("hold incomplete clip")
            if len(pcm) % 2:
                raise ValueError("partial sample")
            return bytes(pcm), final.get("usage")
    raise ValueError("lost connection")
# book-end collect


def receive(socket):
    deadline = time.monotonic() + 25
    for _ in range(1000):
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("voice deadline")
        yield json.loads(socket.recv(timeout=left))
    raise ValueError("event budget")


def realtime(script):
    from websockets.sync.client import connect
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise ValueError("missing key")
    url = "wss://api.openai.com/v1/realtime?" + urlencode({"model": MODELS["voice"]})
    with connect(url, additional_headers={"Authorization": "Bearer " + key},
                 proxy=None, open_timeout=10, close_timeout=3, max_size=262144) as sock:
        events = receive(sock)
        if next(events)["type"] != "session.created":
            raise ValueError("unexpected session")
        sock.send(json.dumps(request(script)))
        return collect(events)


def wav(pcm):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(pcm)
    return buffer.getvalue()


def local_mac(script):
    if sys.platform != "darwin":
        raise ValueError("macOS required")
    with tempfile.TemporaryDirectory() as folder:
        clip = Path(folder) / "voice.aiff"
        subprocess.run(["/usr/bin/say", "-o", str(clip), script],
                       check=True, timeout=25, capture_output=True)
        data = clip.read_bytes()
        if data[:4] != b"FORM" or len(data) < 2048:
            raise ValueError("missing audio")
        return data


def save_new(path, data):
    with path.open("xb") as file:
        file.write(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", choices=sorted(SCRIPTS))
    parser.add_argument("--mode", choices=["fixture", "mac", "live-paid"], default="fixture")
    args = parser.parse_args()
    script = SCRIPTS[args.script]
    print("Private review only.", script)
    path = Path(f"{args.mode}-{args.script}" + (".aiff" if args.mode == "mac" else ".wav"))
    if path.exists():
        raise SystemExit("Output exists. Move the previous preview first.")
    try:
        if args.mode == "mac":
            data, usage = local_mac(script), None
        else:
            pcm, usage = realtime(script) if args.mode == "live-paid" else collect(fixture())
            data = wav(pcm)
        save_new(path, data)
    except Exception as error:
        raise SystemExit("No approved clip. Check " + type(error).__name__) from None
    print(path, len(data), "bytes. Usage", usage)


if __name__ == "__main__":
    main()
