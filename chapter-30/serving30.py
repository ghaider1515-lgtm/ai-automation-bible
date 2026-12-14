"""Bounded single-worker semantic search service. Private loopback only."""
import argparse
import asyncio
from hmac import compare_digest
import json
import math
import os
from pathlib import Path
import sys
from time import perf_counter


def unique(items):
    if len(items) != len(dict(items)):
        raise ValueError("duplicate")
    return dict(items)


def parse(body):
    data = json.loads(body.decode("utf-8"),object_pairs_hook=unique)
    if type(data) is not dict or set(data) != {"query","choices"}:
        raise ValueError("fields")
    choices = data["choices"]
    if type(choices) is not list or not 2 <= len(choices) <= 8:
        raise ValueError("batch")
    batch = [data["query"],*choices]
    for s in batch:
        if type(s) is not str or not s.isprintable() or not 1 <= len(s.strip()) <= len(s) <= 160:
            raise ValueError("text")
    return batch


def rank(model, batch):
    # book-start batch
    vectors = model.encode(batch, normalize_embeddings=True,
                           show_progress_bar=False)
    scores = (vectors[1:] @ vectors[0]).tolist()
    finite = all(map(math.isfinite, scores))
    if len(scores) != len(batch)-1 or not finite:
        raise ValueError("invalid model result")
    return sorted(range(len(scores)),
                  key=scores.__getitem__, reverse=True)
    # book-end batch


def load(device):
    os.environ.update(JOBLIB_MULTIPROCESSING="0",HF_HUB_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-17"))
    from prepare import check
    import torch
    from sentence_transformers import SentenceTransformer
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable")
    torch.set_num_threads(2)
    return SentenceTransformer(str(check("similarity")),device=device,trust_remote_code=False,
                               local_files_only=True,model_kwargs={"use_safetensors":True})


def application(model, token):
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route
    if len(token) < 32 or not token.isascii() or not token.isalnum():
        raise ValueError("use a generated token")
    gate = asyncio.Lock()

    async def request_rank(request):
        supplied = request.headers.get("authorization","").encode()
        if not compare_digest(supplied,("Bearer "+token).encode()):
            return JSONResponse({"error":"unauthorized"},401)
        if request.headers.get("content-type") != "application/json":
            return JSONResponse({"error":"media type"},415)
        try:
            body = bytearray()
            async with asyncio.timeout(4):
                async for chunk in request.stream():
                    if len(body)+len(chunk) > 4096:
                        return JSONResponse({"error":"size"},413)
                    body.extend(chunk)
            batch = parse(body)
        except (ValueError,TimeoutError,RecursionError):
            return JSONResponse({"error":"invalid"},400)
        if gate.locked():
            return JSONResponse({"error":"busy"},429)
        async with gate:
            start = perf_counter()
            order = await asyncio.to_thread(rank,model,batch)
            return JSONResponse({"order":order,"ms":round(1000*(perf_counter()-start),2)})

    return Starlette(routes=[Route("/rank",request_rank,methods=["POST"])])


if __name__ == "__main__":
    import uvicorn
    cli = argparse.ArgumentParser()
    cli.add_argument("--device",choices=["cpu","cuda"],required=True)
    cli.add_argument("--port",type=int,default=8020)
    args = cli.parse_args()
    key = Path(os.environ["RANK_TOKEN_FILE"]).read_text().strip()
    app = application(load(args.device),key)
    uvicorn.run(app,host="127.0.0.1",port=args.port,workers=1,access_log=False,
                proxy_headers=False,limit_concurrency=12,timeout_keep_alive=4)
