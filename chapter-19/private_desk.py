"""Local-only demonstration with fixed routes and unsent output."""
import argparse
import csv
from contextlib import closing
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import math
import os
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "projects/inbox"))
from inbox import Router, RESPONSES

with (HERE.parent/"projects/inbox/training.csv").open(encoding="utf-8",newline="") as f:
    CLASSIFIER = Router(csv.DictReader(f))
RULES = json.loads((HERE/"handbook.json").read_text())
SETTINGS = json.loads((HERE/"settings.json").read_text())
SCHEMA = {"type":"object","properties":{"draft":{"type":"string"}},
          "required":["draft"],"additionalProperties":False}
HOST = "127.0.0.1"


def read_text(text):
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 800:
        raise ValueError("use short practice text")
    return text.strip()


def local_scores(question):
    terms = set(re.findall("[a-z]+", question.lower())) - {"a","the","of","to","for","and","i"}
    return [len(terms & set(re.findall("[a-z]+", row["text"].lower()))) / max(1,len(terms))
            for row in RULES]


def neural_search():
    sys.path.insert(0, str(HERE.parent/"chapter-17"))
    from prepare import check
    path = check("similarity")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    from sentence_transformers import SentenceTransformer
    encoder = SentenceTransformer(str(path),device="cpu",local_files_only=True,
                                  trust_remote_code=False,model_kwargs={"use_safetensors":True})
    index = encoder.encode([row["text"] for row in RULES], normalize_embeddings=True)
    def score(text):
        query = encoder.encode(text, normalize_embeddings=True)
        return (index @ query).tolist()
    return score


# book-start quote
def quote(question, score):
    scores = score(read_text(question))
    valid = all(map(math.isfinite, scores))
    if len(scores) != len(RULES) or not valid:
        raise ValueError("bad score vector")
    order = sorted(range(len(scores)), key=scores.__getitem__,
                   reverse=True)
    first, second = order[:2]
    gap = scores[first] - scores[second]
    if (scores[first] < SETTINGS["min_score"]
            or gap < SETTINGS["min_margin"]):
        return {"review": True, "source": None}
    return {"review": True, "source": RULES[first]}
# book-end quote


def route(text):
    return CLASSIFIER.route(read_text(text), {"min_known_words":2,"min_odds":3})


# book-start request
def request(engine, messages):
    model = SETTINGS[engine]
    if not model or "cloud" in model.lower():
        raise ValueError("select an installed local model")
    body = {"model": model, "messages": messages, "stream": False}
    if engine == "ollama":
        body.update(format=SCHEMA, options={"num_predict": 256})
        return 11434, "/api/chat", body
    if engine != "studio":
        raise ValueError("unsupported engine")
    body["max_tokens"] = 256
    body["response_format"] = {
        "type": "json_schema",
        "json_schema": {"name": "reply", "strict": True,
                        "schema": SCHEMA},
    }
    return 1234, "/v1/chat/completions", body
# book-end request


def unique(pairs):
    if len(pairs) != len(dict(pairs)):
        raise ValueError("duplicate field")
    return dict(pairs)


def exchange(engine, messages):
    port, path, payload = request(engine, messages)
    headers = {"Content-Type":"application/json"}
    if engine == "studio" and os.environ.get("LM_API_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["LM_API_TOKEN"]
    with closing(HTTPConnection(HOST, port, timeout=45)) as conn:
        conn.request("POST",path,body=json.dumps(payload).encode(),headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError("check local runtime and model")
        data = response.read(65537)
        if len(data) > 65536:
            raise ValueError("large response")
        parsed = json.loads(data, object_pairs_hook=unique)
    if engine == "ollama":
        if parsed.get("done") is not True or parsed.get("done_reason") != "stop":
            raise ValueError("unfinished")
        message = parsed["message"]
    else:
        choice, = parsed["choices"]
        if choice["finish_reason"] != "stop":
            raise ValueError("unfinished")
        message = choice["message"]
    if message.get("tool_calls"):
        raise ValueError("unexpected tool")
    result = json.loads(message["content"], object_pairs_hook=unique)
    if not isinstance(result,dict) or set(result) != {"draft"}:
        raise ValueError("unexpected fields")
    return read_text(result["draft"])


def draft(text, engine):
    label = route(text)
    if label not in RESPONSES:
        return {"review":True,"draft":None}
    source = RESPONSES[label]
    if engine == "template":
        reply = source
    else:
        reply = exchange(engine, [{"role":"user","content":
            "Return JSON with only a draft string. Rephrase this approved text. "
            "Keep the question. Do not promise anything. " + source}])
    return {"review":True,"source":source,"draft":reply}


def dispatch(action, text, score=local_scores, engine="template"):
    if action == "quote":
        return quote(text,score)
    if action == "classify":
        return {"review":True,"queue":route(text)}
    if action == "draft":
        return draft(text,engine)
    raise ValueError("unknown action")


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def log_message(self,*args):
        pass

    def reply(self, code, payload):
        data = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if (self.headers.get("Host") != HOST+":"+str(self.server.server_port)
                or "Origin" in self.headers or self.headers.get("Content-Type") != "application/json"):
            return self.reply(403,{"review":True})
        lengths = self.headers.get_all("Content-Length",[])
        if (len(lengths) != 1 or not re.fullmatch("[0-9]{1,4}",lengths[0])
                or "Transfer-Encoding" in self.headers or int(lengths[0]) > 4096):
            return self.reply(400,{"review":True})
        try:
            raw = self.rfile.read(int(lengths[0]))
            body = json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
            if len(raw) != int(lengths[0]) or not isinstance(body,dict) or set(body) != {"text"}:
                raise ValueError()
            result = dispatch(self.path[1:], body["text"], self.server.score, self.server.engine)
        except (ValueError,RecursionError):
            return self.reply(400,{"review":True})
        except Exception:
            return self.reply(503,{"review":True})
        self.reply(200,result)


def server(score, engine):
    service = HTTPServer((HOST,0),Handler)
    service.score, service.engine = score,engine
    return service


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["quote","classify","draft","serve"])
    parser.add_argument("text",nargs="?",default="duplicate invoice charge")
    parser.add_argument("--semantic",action="store_true")
    parser.add_argument("--engine",choices=["template","ollama","studio"],default="template")
    args = parser.parse_args()
    score = neural_search() if args.semantic else local_scores
    if args.action == "serve":
        with server(score,args.engine) as service:
            print(f"Local API http://{HOST}:{service.server_port}",flush=True)
            try:
                service.serve_forever()
            except KeyboardInterrupt:
                pass
    else:
        print(json.dumps(dispatch(args.action,args.text,score,args.engine),indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        raise SystemExit("Hold for review. Check " + type(error).__name__) from None
