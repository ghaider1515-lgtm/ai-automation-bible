"""Local CPU token timing from the pinned Chapter 17 causal model."""
import json
import os
from pathlib import Path
import statistics
import sys
from time import perf_counter

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"chapter-17"))
from prepare import check, MODELS

PROMPT = "List the tools a watch repair shop might use to organize a workbench."
COUNT = 24


class Stamps:
    def __init__(self, prompt):
        self.prompt = prompt
        self.events = []
        self.ids = []

    def put(self, values):
        now = perf_counter()
        if self.prompt is not None:
            if values.tolist() != self.prompt:
                raise ValueError("unexpected first callback")
            self.prompt = None
            return
        if values.numel() != 1:
            raise ValueError("this timer expects a single token")
        self.events.append(now)
        self.ids.append(values.item())

    def end(self):
        pass


# book-start timing
def intervals(start, events):
    if len(events) < 2 or start > events[0]:
        raise ValueError("need a start and two tokens")
    if any(a >= b for a, b in zip(events, events[1:])):
        raise ValueError("check timestamp order")
    first_ms = 1000 * (events[0] - start)
    rate = (len(events) - 1) / (events[-1] - events[0])
    return first_ms, rate
# book-end timing


def main():
    import torch
    import transformers as tf
    torch.set_num_threads(2)
    torch.manual_seed(20)
    folder = check("generate")
    options = {"local_files_only":True,"trust_remote_code":False}
    model = tf.AutoModelForCausalLM.from_pretrained(
        folder, **options, use_safetensors=True).eval()
    tokenizer = tf.AutoTokenizer.from_pretrained(folder, **options)
    x = tokenizer(PROMPT, return_tensors="pt")
    length = x["input_ids"].shape[1]
    rows = []
    with torch.inference_mode():
        for n in range(6):
            clock = Stamps(x["input_ids"].tolist())
            start = perf_counter()
            tokens = model.generate(**x, do_sample=False, min_new_tokens=COUNT,
                                    max_new_tokens=COUNT, streamer=clock)
            elapsed_ms = 1000*(perf_counter()-start)
            if clock.ids != tokens[0,length:].tolist() or len(clock.ids) != COUNT:
                raise ValueError("callback count mismatch")
            latency, rate = intervals(start, clock.events)
            rows.append({"warmup": n==0, "first_ms":latency, "decode_tps":rate,
                         "elapsed_ms":elapsed_ms, "ids":clock.ids,
                         "timestamps_ms":[1000*(stamp-start) for stamp in clock.events]})
    medians = {k:statistics.median(row[k] for row in rows[1:])
               for k in ("first_ms","decode_tps","elapsed_ms")}
    print(json.dumps({"device":str(model.device), "threads":torch.get_num_threads(),
                      "torch":torch.__version__,"transformers":tf.__version__,
                      "model":MODELS["generate"]["repo"],"revision":folder.name,
                      "dtype":str(model.dtype),"input_tokens":length,
                      "output_tokens":COUNT,"median":medians,"runs":rows},indent=2))


if __name__ == "__main__":
    main()
