"""Two optional paid integrations. Default clients return clearly labeled fixtures."""
import argparse
import io
import json
import os
from pathlib import Path
from types import SimpleNamespace as Object

SETTINGS = json.loads(Path(__file__).with_name("providers.json").read_text())
BRIEF = "A single unbranded empty brass parts tray on a clean workbench, no lettering."
NOTE = "The part arrived. Inspection has not started."


class Fixture:
    def chat_completion(self, **kwargs):
        message = Object(content="The part is here and awaits inspection.")
        return Object(choices=[Object(message=message,finish_reason="stop")],
                      usage=Object(total_tokens=37))

    def text_to_image(self, prompt, **kwargs):
        from PIL import Image
        # A solid swatch checks transport and file handling, not model quality.
        return Image.new("RGB",(64,64),"#b39363")


# book-start text
def draft(client):
    response = client.chat_completion(
        model=SETTINGS["chat"], max_tokens=160,
        messages=[{"role": "user", "content":
                   "Restate without promising a date. " + NOTE}],
    )
    choice, = response.choices
    text = choice.message.content
    if choice.finish_reason != "stop" or not isinstance(text, str):
        raise ValueError("incomplete draft")
    if not 1 <= len(text.strip()) <= 500:
        raise ValueError("check length")
    return {"draft": text, "needs_review": True,
            "tokens": getattr(response.usage, "total_tokens", None)}
# book-end text


# book-start image
def render(client):
    picture = client.text_to_image(
        BRIEF, model=SETTINGS["image"], width=512, height=512)
    if not (1 <= picture.width <= 1024
            and 1 <= picture.height <= 1024):
        raise ValueError("unexpected dimensions")
    pixels = picture.convert("RGB")
    pixels.info.clear()
    buffer = io.BytesIO()
    pixels.save(buffer, format="PNG")
    return buffer.getvalue()
# book-end image


def save(client, path):
    if path.exists():
        raise FileExistsError("move the previous preview")
    data = render(client)
    with path.open("xb") as stream:
        stream.write(data)
    return {"bytes": len(data), "file": path.name, "needs_review": True}


def connect(task, paid):
    if not paid:
        return Fixture()
    from huggingface_hub import InferenceClient
    token = os.getenv("HF_TOKEN")
    if not token or not token.startswith("hf_"):
        raise ValueError("missing scoped Hugging Face credential")
    provider = SETTINGS["image_provider"] if task == "image" else None
    return InferenceClient(provider=provider, api_key=token, timeout=30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task",choices=["chat","image"])
    parser.add_argument("--live-paid", action="store_true")
    args = parser.parse_args()
    mode = "live" if args.live_paid else "fixture"
    print(mode.upper(), "Private review only")
    try:
        client = connect(args.task, args.live_paid)
        if args.task == "image":
            result = save(client, Path(mode+"-tray.png"))
        else:
            result = draft(client)
        print(json.dumps(result))
    except Exception as exc:
        raise SystemExit("Hold. Inspect " + type(exc).__name__) from None
