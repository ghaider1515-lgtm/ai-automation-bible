"""Fine-tune the last encoder block in memory. Never modifies a cached snapshot."""
import csv
import json
import os
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
LABELS = ["service","delivery"]


def dataset():
    with (HERE/"examples.csv").open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    unique = {" ".join(r["text"].lower().split()) for r in rows}
    if "" in unique or len(unique) != len(rows):
        raise ValueError("empty or duplicate row")
    if any(r["split"] not in ("train","dev","test") or r["label"] not in LABELS for r in rows):
        raise ValueError("check split or label")
    return rows


def run():
    os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    sys.path.insert(0,str(HERE.parent / "chapter-17"))
    from prepare import check
    import torch
    from torch import nn
    from transformers import AutoTokenizer, AutoModel
    torch.set_num_threads(2)
    torch.manual_seed(23)
    torch.use_deterministic_algorithms(True)
    path = check("similarity")
    opts = {"trust_remote_code":False,"local_files_only":True}
    tokenizer = AutoTokenizer.from_pretrained(path, **opts)
    encoder = AutoModel.from_pretrained(path, **opts, use_safetensors=True)
    rows = dataset()
    data = tokenizer([r["text"] for r in rows],padding=True,return_tensors="pt")
    y = torch.tensor([LABELS.index(r["label"]) for r in rows])
    split = {s:torch.tensor([r["split"]==s for r in rows]) for s in ("train","dev","test")}

    def embed(mask):
        inputs = {k:v[mask] for k,v in data.items()}
        states = encoder(**inputs).last_hidden_state
        weight = inputs["attention_mask"].unsqueeze(-1)
        return (states * weight).sum(1) / weight.sum(1)

    # book-start freeze
    encoder.requires_grad_(False)
    last = encoder.encoder.layer[-1]
    last.requires_grad_(True)
    head = nn.Linear(encoder.config.hidden_size, len(LABELS))
    optimizer = torch.optim.AdamW([
        {"params": last.parameters(), "lr": 0.00005},
        {"params": head.parameters(), "lr": 0.005},
    ])
    # book-end freeze
    before = next(last.parameters()).detach().clone()
    encoder.eval()
    with torch.no_grad():
        train = embed(split["train"])
        unit = nn.functional.normalize
        centers = unit(torch.stack([train[y[split["train"]]==i].mean(0) for i in range(2)]))
    trace = []
    start = perf_counter()
    for epoch in range(6):
        # book-start step
        encoder.train()
        optimizer.zero_grad(set_to_none=True)
        logits = head(embed(split["train"]))
        loss = nn.functional.cross_entropy(logits, y[split["train"]])
        loss.backward()
        optimizer.step()
        # book-end step
        encoder.eval()
        with torch.no_grad():
            dev = head(embed(split["dev"])).argmax(-1)
            correct = int((dev == y[split["dev"]]).sum())
        trace.append({"epoch":epoch+1,"train_loss":round(loss.item(),5),"dev_correct":correct})
    elapsed = perf_counter() - start
    with torch.no_grad():
        test = split["test"]
        tuned = head(embed(test)).argmax(-1)
        changed = not torch.equal(before,next(last.parameters()))
        # Reload original checkpoint only for the independent frozen baseline.
        encoder = AutoModel.from_pretrained(path, **opts, use_safetensors=True).eval()
        baseline = (unit(embed(test)) @ centers.T).argmax(-1)
        return {"epochs":trace, "training_seconds":round(elapsed,3), "updated":changed,
                "trainable":sum(p.numel() for g in optimizer.param_groups for p in g["params"]),
                "test_labels":y[test].tolist(),"frozen":baseline.tolist(),"tuned":tuned.tolist(),
                "baseline_correct":int((baseline==y[test]).sum()),
                "tuned_correct":int((tuned==y[test]).sum())}


if __name__ == "__main__":
    result = run()
    if not result["updated"]:
        raise SystemExit("unchanged layer")
    print(json.dumps(result,indent=2))
