"""Local PDF assistant or company chat. Optional offline neural retrieval and generation."""
import argparse
import os
import sys
from library25 import HERE, terms, answer, pages, policies


def neural():
    sys.path.insert(0,str(HERE.parent/"chapter-17"))
    os.environ.update(HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    from prepare import check
    from sentence_transformers import SentenceTransformer
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    options = dict(trust_remote_code=False,local_files_only=True)
    embed = SentenceTransformer(str(check("similarity")), device="cpu", **options,
                                model_kwargs={"use_safetensors":True})
    path = check("summary")
    model = AutoModelForSeq2SeqLM.from_pretrained(path, **options,use_safetensors=True).eval()
    tokenizer = AutoTokenizer.from_pretrained(path, **options)

    def encode(batch):
        return embed.encode(batch,show_progress_bar=False).tolist()

    def complete(question, evidence):
        prompt = f"Question: {question}\nContext: {evidence}"
        ids = tokenizer(prompt, return_tensors="pt")
        tokens = model.generate(**ids,max_new_tokens=48,do_sample=False)
        span = tokenizer.decode(tokens[0], skip_special_tokens=True).strip()
        # The teaching facts end with the requested place or time.
        if not terms(span) - terms(question):
            return None
        if not evidence.endswith(" " + span + "."):
            return None
        return evidence
    return encode, complete


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("source",choices=["pdf","desk"])
    cli.add_argument("question",nargs="?")
    cli.add_argument("--neural",action="store_true")
    args = cli.parse_args()
    chunks = pages() if args.source == "pdf" else policies()
    options = neural() if args.neural else ()
    if args.question:
        print(answer(args.question,chunks,*options))
    else:
        for _ in range(10):
            query = input("Question (blank to exit) ").strip()
            if not query:
                break
            print(answer(query,chunks,*options))
