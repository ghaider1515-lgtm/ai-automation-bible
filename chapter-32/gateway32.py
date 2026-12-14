"""Optional paid adapter. The Chapter 13 client disables automatic retries."""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chapter-13"))
import frontdesk as api
from hybrid32 import SETTINGS

SCHEMA = {"type":"object","properties":{"action":{"type":"string","enum":["inspect","track","hold"]}},
          "required":["action"],"additionalProperties":False}


def select(client, fields):
    if fields != {"department":"shipping","item_state":"damaged"}:
        raise ValueError("scope")
    reply = client.responses.create(
        model=SETTINGS["model"],store=False,max_output_tokens=SETTINGS["max_output"],
        instructions="Route damage to inspect, a moving parcel to track and uncertainty to hold.",
        input=json.dumps(fields),text={"format":{"type":"json_schema","strict":True,
            "name":"action","schema":SCHEMA}})
    usage = []
    api.record(reply,usage)
    try:
        result = json.loads(reply.output_text,object_pairs_hook=api.unique)
    except ValueError:
        result = None
    return result,usage[0]["input"],usage[0]["output"]


def live(fields):
    with api.connect(live=True) as client:
        return select(client,fields)
