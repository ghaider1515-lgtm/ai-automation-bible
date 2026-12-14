"""Two review-only projects using Responses. Default transport stays offline."""
import argparse
import json
import os
from pathlib import Path
import secrets

import httpx2
import openai

MODELS = json.loads(Path(__file__).with_name("models.json").read_text())
NOTE = "Ticket 007. Is the brass washer ready?"
QUESTION = "Is the brass washer ready?"
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "category": {"type": "string", "enum": ["status", "review"]},
        "quote": {"type": "string"}
    },
    "required": ["category", "quote"]
}
TOOL = {
    "type": "function", "name": "check_ready", "strict": True,
    "description": "Read the current ticket's part status.",
    "parameters": {"type": "object", "properties": {},
                   "required": [], "additionalProperties": False}
}


def replay(request):
    """Tiny synthetic API fixtures. Never forward the request."""
    if request.url.path != "/v1/responses":
        raise AssertionError("unexpected path")
    payload = json.loads(request.content)
    if payload.get("tools"):
        item = {"type": "function_call", "call_id": "call_demo",
                "id": "fc_demo", "name": "check_ready", "arguments": "{}",
                "status": "completed"}
    else:
        if "text" in payload:
            answer = json.dumps({"category": "status", "quote": QUESTION})
        else:
            answer = "The brass washer is ready."
        item = {"id": "msg_demo", "type": "message", "role": "assistant",
                "status": "completed", "content": [
                    {"type": "output_text", "text": answer, "annotations": []}]}
    return httpx2.Response(200, json={
        "id": "resp_demo", "object": "response", "status": "completed",
        "model": payload["model"], "output": [item], "created_at": 0,
        "usage": {"input_tokens": 120, "output_tokens": 20, "total_tokens": 140}
    })


def connect(live=False, handler=replay):
    if live:
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise ValueError("set a project key only for an authorized live run")
        client = httpx2.Client(trust_env=False)
        url = "https://api.openai.com/v1"
    else:
        key = secrets.token_hex(16)
        client = httpx2.Client(transport=httpx2.MockTransport(handler), trust_env=False)
        url = "https://mock.invalid/v1"
    return openai.OpenAI(api_key=key, base_url=url, timeout=20.0,
                         max_retries=0, http_client=client)


def record(response, ledger):
    usage = response.usage
    ledger.append({"model": response.model, "status": response.status,
                   "input": usage.input_tokens if usage else None,
                   "output": usage.output_tokens if usage else None})
    if response.status != "completed":
        raise ValueError("hold incomplete response")
    if any(block.type == "refusal" for item in response.output
           if item.type == "message" for block in item.content):
        raise ValueError("hold refusal")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


# book-start route
def route(client, ledger):
    answer = client.responses.create(
        model=MODELS["text"], store=False, max_output_tokens=512,
        instructions="Label the request. Quote its exact question.",
        input=NOTE,
        text={"format": {"type": "json_schema", "name": "route",
                         "strict": True, "schema": SCHEMA}},
    )
    record(answer, ledger)
    result = json.loads(answer.output_text, object_pairs_hook=unique)
    if result != {"category": "status", "quote": QUESTION}:
        return "review"
    return "status"
# book-end route


def lookup(client, ledger):
    history = [{"role": "user", "content": QUESTION}]
    first = client.responses.create(
        model=MODELS["text"], input=history, tools=[TOOL], store=False,
        tool_choice={"type": "function", "name": "check_ready"},
        include=["reasoning.encrypted_content"], parallel_tool_calls=False,
        instructions="Use the supplied status tool once.", max_output_tokens=512)
    record(first, ledger)
    calls = [item for item in first.output if item.type == "function_call"]
    if len(calls) != 1 or calls[0].name != TOOL["name"]:
        raise ValueError("unexpected tool plan")
    call = calls[0]
    if json.loads(call.arguments, object_pairs_hook=unique) != {}:
        raise ValueError("no lookup parameters allowed")
    # The application binds the trusted session to this ticket.
    ticket = "007"
    authorized = {"007": {"part": "brass washer", "ready": True}}
    status = authorized[ticket]
    # book-start follow
    history.extend(first.output)
    history.append({
        "type": "function_call_output", "call_id": call.call_id,
        "output": json.dumps(status),
    })
    last = client.responses.create(
        model=MODELS["text"], input=history, store=False,
        instructions="Draft one sentence using only the lookup.",
        max_output_tokens=512,
    )
    record(last, ledger)
    # book-end follow
    if not last.output_text.strip() or len(last.output_text) > 300:
        raise ValueError("hold draft")
    return {"source": status, "review_draft": last.output_text}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=["route", "lookup"])
    parser.add_argument("--live-paid", action="store_true")
    args = parser.parse_args()
    ledger = []
    print("LIVE PAID" if args.live_paid else "OFFLINE FIXTURES")
    try:
        with connect(args.live_paid) as client:
            result = (route if args.task == "route" else lookup)(client, ledger)
            print(json.dumps(result))
    except openai.APIStatusError as err:
        raise SystemExit(f"Hold for review. HTTP {err.status_code}") from None
    except (openai.APIError, ValueError, TypeError, AttributeError):
        raise SystemExit("Hold for review. Inspect configuration and response.") from None
    finally:
        print("Usage", json.dumps(ledger))


if __name__ == "__main__":
    main()
