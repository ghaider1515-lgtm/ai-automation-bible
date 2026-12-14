"""One model per process. Use only the pinned files already present on disk."""
import argparse
import json
import os
from pathlib import Path
from time import perf_counter
import wave
from prepare import MODELS, check

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

LOCAL = {"trust_remote_code": False, "local_files_only": True}
PASSAGE = "The technician checked the seal. The spare part is in drawer seven."


def audio(path):
    import numpy as np
    with wave.open(str(path), "rb") as source:
        if source.getparams()[:3] != (1, 2, 16000):
            raise ValueError("use mono 16-bit PCM at 16 kHz")
        length = source.getnframes()
        if not 1600 <= length <= 16_000 * 20:
            raise ValueError("supply between 0.1 and 20 seconds")
        raw = source.readframes(length)
        if len(raw) != length * 2:
            raise ValueError("truncated audio")
    samples = np.frombuffer(raw, dtype="<i2").astype("float32") / 32768
    if abs(samples).max() < 0.001:
        raise ValueError("check silence")
    return samples


# book-start sentiment
def sentiment(folder, device):
    from transformers import pipeline
    classify = pipeline(
        "text-classification", model=str(folder),
        device=device, trust_remote_code=False,
        model_kwargs={"use_safetensors": True},
    )
    texts = ["Excellent service.", "A very poor repair."]
    return lambda: classify(texts, batch_size=2)
# book-end sentiment


def entity_demo(folder, device):
    from transformers import pipeline
    tag = pipeline("token-classification", model=str(folder),
                   device=device, trust_remote_code=False,
                   model_kwargs={"use_safetensors": True},
                   aggregation_strategy="simple")
    text = "Maya visited London on Tuesday."
    def run():
        return [{"text": text[x["start"]:x["end"]], "label": x["entity_group"]}
                for x in tag(text)]
    return run


# book-start similar
def similarity(folder, device):
    from sentence_transformers import SentenceTransformer
    encoder = SentenceTransformer(
        str(folder), device=device, **LOCAL,
        model_kwargs={"use_safetensors": True},
    )
    texts = ["Where is my parcel?", "Track my shipment.",
             "Replace the screen."]

    def rank():
        vectors = encoder.encode(texts, normalize_embeddings=True)
        scores = vectors[1:] @ vectors[0]
        return dict(zip(texts[1:], scores.tolist()))
    return rank
# book-end similar


def transcribe(folder, device, path):
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    processor = WhisperProcessor.from_pretrained(folder, **LOCAL)
    model = WhisperForConditionalGeneration.from_pretrained(
        folder, **LOCAL, use_safetensors=True).to(device).eval()
    samples = audio(path)
    # This English checkpoint already specifies the no-timestamps token.
    # Use the model's current no-timestamps generation path.
    model.config.forced_decoder_ids = None
    model.generation_config.forced_decoder_ids = None
    model.generation_config.max_length = 98
    model.generation_config.do_sample = False

    # book-start listen
    def listen():
        features = processor(
            samples, sampling_rate=16000,
            return_tensors="pt", return_attention_mask=True,
        ).to(device)
        ids = model.generate(**features)
        texts = processor.batch_decode(
            ids, skip_special_tokens=True,
            clean_up_tokenization_spaces=False)
        return texts[0].strip()
    # book-end listen
    return listen


def extract(folder, device):
    from transformers import AutoModelForQuestionAnswering, AutoTokenizer
    model = AutoModelForQuestionAnswering.from_pretrained(
        folder, **LOCAL, use_safetensors=True).to(device).eval()
    tok = AutoTokenizer.from_pretrained(folder, **LOCAL)

    def run():
        x = tok("Where is the spare part?", PASSAGE, return_offsets_mapping=True,
                return_tensors="pt")
        offsets = x.pop("offset_mapping")[0].tolist()
        context = [i for i, part in enumerate(x.sequence_ids()) if part == 1]
        y = model(**x.to(device))
        start = y.start_logits[0].tolist()
        end = y.end_logits[0].tolist()
        # Keep the span ordered, inside the passage and at most 12 tokens long.
        _, a, b = max((start[i]+end[j], i, j) for i in context for j in context
                      if i <= j < i + 12)
        return PASSAGE[offsets[a][0]:offsets[b][1]]
    return run


def language(folder, device, summary):
    from transformers import AutoModelForCausalLM, AutoModelForSeq2SeqLM, AutoTokenizer
    model_type = AutoModelForSeq2SeqLM if summary else AutoModelForCausalLM
    model = model_type.from_pretrained(folder, **LOCAL, use_safetensors=True).to(device).eval()
    tok = AutoTokenizer.from_pretrained(folder, **LOCAL)

    def run():
        if summary:
            prompt = "Summarize: " + PASSAGE
        else:
            prompt = tok.apply_chat_template(
                [{"role":"user", "content":"Write one short question about a repair."}],
                tokenize=False, add_generation_prompt=True)
        x = tok(prompt, return_tensors="pt", add_special_tokens=summary).to(device)
        ids = model.generate(**x, max_new_tokens=36, do_sample=False)
        offset = 0 if summary else x["input_ids"].shape[1]
        return tok.decode(ids[0, offset:], skip_special_tokens=True).strip()
    return run


def image_demo(folder, device):
    from PIL import Image, ImageDraw
    from transformers import ViTImageProcessorPil, AutoModelForImageClassification
    model = AutoModelForImageClassification.from_pretrained(
        folder, **LOCAL, use_safetensors=True).to(device).eval()
    processor = ViTImageProcessorPil.from_pretrained(folder, **LOCAL)
    # Synthetic pattern for checking the interface. No claim of ground truth.
    card = Image.new("RGB", (224, 224), "white")
    pen = ImageDraw.Draw(card)
    for x in range(0, 224, 28):
        pen.rectangle((x, 0, x+13, 223), fill="black")
    def run():
        x = processor(images=card, return_tensors="pt").to(device)
        scores = model(**x).logits[0].softmax(dim=0)
        return [{"label":model.config.id2label[i], "score":scores[i].item()}
                for i in scores.topk(3).indices.tolist()]
    return run


def build(task, folder, device, path):
    if task == "speech":
        return transcribe(folder, device, path)
    if task in ("generate","summary"):
        return language(folder, device, task == "summary")
    return {"sentiment": sentiment, "entities": entity_demo, "answer": extract,
            "image": image_demo, "similarity": similarity}[task](folder, device)


# book-start timer
def measure(infer, synchronize):
    synchronize()
    then = perf_counter()
    result = infer()
    synchronize()
    return result, round(1000 * (perf_counter() - then), 2)
# book-end timer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=MODELS)
    parser.add_argument("--wav", type=Path)
    parser.add_argument("--device", choices=["cpu","cuda","mps"], default="cpu")
    args = parser.parse_args()
    if args.task == "speech" and not args.wav:
        parser.error("supply --wav with a short synthetic recording")
    folder = check(args.task)
    import torch
    import transformers
    if args.device == "mps" and not torch.backends.mps.is_available():
        raise SystemExit("No MPS device")
    if args.device == "cuda" and not torch.cuda.is_available():
        raise SystemExit("No CUDA device")
    torch.manual_seed(17)
    if args.device == "cpu":
        torch.set_num_threads(2)
    sync = {"cuda": torch.cuda.synchronize, "mps": torch.mps.synchronize,
            "cpu": lambda: None}[args.device]
    started = perf_counter()
    infer = build(args.task, folder, args.device, args.wav)
    sync()
    setup = round(1000*(perf_counter()-started), 2)
    with torch.inference_mode():
        first, warmup = measure(infer, sync)
        result, repeat = measure(infer, sync)
    print(json.dumps({"task": args.task, "device": args.device,
                      "torch": torch.__version__, "transformers": transformers.__version__,
                      "revision": MODELS[args.task]["revision"], "setup_ms": setup,
                      "first_ms": warmup, "repeat_ms": repeat, "same": first == result,
                      "result": result}, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
