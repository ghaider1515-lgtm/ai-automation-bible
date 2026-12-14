"""A fixed local client with a learned route and three permitted calls."""
import argparse
import asyncio
import csv
from pathlib import Path
import sys
from jsonschema import Draft202012Validator
from mcp import Client
from mcp.client.stdio import StdioServerParameters
import bench

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "projects/inbox"))
from inbox import Router

POLICY = {
    "battery": (1850, "Bench inspection required before a quote."),
    "screen": (4900, "Check frame alignment before a quote."),
}
REVISION = "2026-07-28"
PROGRAM = StdioServerParameters(command=sys.executable, args=[str(HERE / "desk_server.py")])


def schema(properties):
    return Draft202012Validator({"type": "object", "properties": properties,
        "required": list(properties), "additionalProperties": False})


PART = schema({"part": {"enum": list(POLICY)}})
RULES = {"catalog": PART, "handbook": PART, "subtotal": schema({
    "cents": {"type": "integer", "minimum": 1, "maximum": 50000},
    "count": {"type": "integer", "minimum": 1, "maximum": 5}})}


# book-start call
async def ask(client, name, arguments, expected):
    if name not in RULES or not RULES[name].is_valid(arguments):
        raise ValueError("call outside policy")
    reply = await client.call_tool(name, arguments)
    if reply.is_error:
        raise ValueError("tool failed")
    return bench.checked(reply.structured_content, expected)
# book-end call


async def estimate(subject: str, part: str, count: int) -> dict:
    if part not in POLICY or len(subject) > 160:
        raise ValueError("check request")
    bench.multiply(1, count)
    with (HERE.parent / "projects/inbox/training.csv").open(encoding="utf-8", newline="") as f:
        route = Router(csv.DictReader(f)).route(subject, {"min_known_words": 2, "min_odds": 3})
    if route != "repair":
        return {"status": "manual routing", "calls": 0}
    unit, rule = POLICY[part]
    async with asyncio.timeout(12):
        async with Client(PROGRAM, mode=REVISION, read_timeout_seconds=3) as client:
            listing = await client.list_tools()
            if sorted(t.name for t in listing.tools) != sorted(RULES) or listing.next_cursor:
                raise ValueError("review server inventory")
            args = {"part": part}
            cents = await ask(client, "catalog", args, unit)
            note = await ask(client, "handbook", args, rule)
            total = await ask(client, "subtotal", {"cents": cents, "count": count}, unit * count)
            return {"revision": client.protocol_version, "part": part, "quantity": count,
                    "parts_usd": f"{total // 100}.{total % 100:02d}", "rule": note,
                    "status": "review only", "calls": 3}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("part", choices=POLICY)
    parser.add_argument("count", type=int)
    parser.add_argument("--subject", default="repair estimate")
    request = parser.parse_args()
    try:
        print(asyncio.run(estimate(request.subject, request.part, request.count)))
    except (ValueError, TimeoutError, OSError) as exc:
        sys.exit(f"Manual review required ({type(exc).__name__})")
