"""Local LangGraph replay lab. An approval only saves a draft to a private queue."""
import argparse
import csv
import os
from pathlib import Path
import sys
from typing import TypedDict

for key in ("LANGSMITH_TRACING", "LANGCHAIN_TRACING_V2", "LANGCHAIN_TRACING"):
    os.environ[key] = "false"

from langchain.tools import tool
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.prompts import ChatPromptTemplate
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import START, END, StateGraph
from langgraph.types import Command, interrupt
import records as data

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"projects/inbox"))
from inbox import Router


class Work(TypedDict, total=False):
    job: str
    route: str
    draft: str
    approved: bool
    ticket: str
    parts: str
    reads: int
    status: str


def route(state: Work):
    with (HERE.parent / "projects/inbox/training.csv").open(encoding="utf-8", newline="") as f:
        label = Router(csv.DictReader(f)).route(data.REQUESTS[state["job"]],
                                                {"min_known_words":2, "min_odds":3})
    return {"route": label or "unknown"}


# book-start draft
def draft(state: Work):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Give one tracking instruction."),
        ("human", "{question}"),
    ])
    model = FakeListChatModel(responses=[data.REPLY])
    chain = prompt | model
    question = data.REQUESTS[state["job"]]
    reply = chain.invoke({"question": question})
    if reply.content != data.REPLY:
        raise ValueError("review wording")
    return {"draft": reply.content}
# book-end draft


# book-start review
def review(state: Work):
    decision = interrupt({
        "job": state["job"],
        "draft": state["draft"],
        "action": "save locally",
    })
    return {"approved": decision is True}
# book-end review


def hold(state: Work):
    return {"status":"needs review"}


def support(folder: Path):
    graph = StateGraph(Work)

    def queue(state: Work):
        if not state["approved"] or state["draft"] != data.REPLY:
            raise ValueError("no approval")
        data.save(folder, state["job"], state["draft"])
        return {"status":"draft saved"}

    for name, node in [("route",route), ("draft_reply",draft), ("review",review),
                       ("queue",queue), ("hold",hold)]:
        graph.add_node(name, node)
    graph.add_edge(START, "route")
    graph.add_conditional_edges("route",
        lambda s: "draft_reply" if s["route"] == "shipping" else "hold")
    graph.add_edge("draft_reply", "review")
    graph.add_conditional_edges("review", lambda s: "queue" if s["approved"] else "hold")
    for name in ["queue","hold"]:
        graph.add_edge(name, END)
    return graph


@tool
def lookup(ticket: str) -> str:
    """Look up a missing parts value in a synthetic secondary ledger."""
    return data.SUPPLEMENT.get(ticket, "")


class SimulatedFailure(RuntimeError):
    pass


def documents(folder: Path, crash: bool):
    graph = StateGraph(Work)

    def read(state: Work):
        doc = state["job"]
        return {"ticket":data.extract(doc,"ticket"), "parts":data.extract(doc,"parts"),
                "reads":1}

    def supplement(state: Work):
        ticket = state["ticket"]
        return {"parts":lookup.invoke({"ticket":ticket}), "reads":2}

    def store(state: Work):
        if not data.valid(state):
            raise ValueError("invalid amount")
        data.save(folder, state["job"], state["ticket"]+" "+state["parts"])
        if crash:
            raise SimulatedFailure("queue committed before checkpoint")
        return {"status":"record saved"}

    graph.add_node("decide", lambda state: {"status":"checking"})
    for name, node in [("read",read), ("supplement",supplement), ("store",store), ("hold",hold)]:
        graph.add_node(name, node)
    graph.add_edge(START, "decide")
    graph.add_conditional_edges("decide", data.choose)
    graph.add_edge("read", "decide")
    graph.add_edge("supplement", "decide")
    for name in ["store","hold"]:
        graph.add_edge(name, END)
    return graph


def execute(folder: Path, job: str, action: str):
    if job not in data.REQUESTS and job not in data.DOCUMENTS:
        raise ValueError("unknown job")
    folder.mkdir(mode=0o700, exist_ok=True)
    config = {"configurable":{"thread_id":job}, "recursion_limit":12}
    is_support = job in data.REQUESTS
    builder = support(folder) if is_support else documents(folder, action=="fail")
    with SqliteSaver.from_conn_string(str(folder/"steps.db")) as memory:
        graph = builder.compile(checkpointer=memory)
        before = graph.get_state(config)
        if action in ("start","fail") and not before.values and not before.next:
            if is_support and action == "fail":
                raise ValueError("failure drill requires a document")
            value = {"job":job, "reads":0}
        elif action in ("approve","reject") and is_support and before.next == ("review",) and before.interrupts:
            value = Command(resume=action=="approve")
        elif action == "retry" and not is_support and before.next == ("store",):
            value = None
        else:
            raise ValueError("operation does not match saved state")
        graph.invoke(value, config, durability="sync")
        saved = graph.get_state(config)
        return saved.interrupts[0].value if saved.interrupts else saved.values


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("job",choices=[*data.REQUESTS,*data.DOCUMENTS])
    parser.add_argument("action",choices=["start","fail","approve","reject","retry"])
    args = parser.parse_args()
    try:
        print(execute(Path.cwd()/".lab23", args.job, args.action))
    except (SimulatedFailure, ValueError) as exc:
        sys.exit(str(exc))
