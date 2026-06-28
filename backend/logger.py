import json
from pathlib import Path
from datetime import datetime
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

LOG_FILE = Path("agent_execution.log")


def log(text: str):
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(text)
        f.write("\n")
        f.write("=" * 100)
        f.write("\n")


def log_event(node_name: str, state: dict):

    log(f"\nNODE : {node_name}")
    log(f"TIME : {datetime.now()}")

    messages = state.get("messages", [])

    if not messages:
        log("No messages")
        return

    last = messages[-1]

    if isinstance(last, HumanMessage):
        log("TYPE : Human")
        log(last.content)

    elif isinstance(last, AIMessage):
        log("TYPE : AI")
        log(last.content)

        if last.tool_calls:
            log("TOOL CALLS")
            log(json.dumps(last.tool_calls, indent=4))

    elif isinstance(last, ToolMessage):
        log("TYPE : Tool Response")
        log(last.content)

    else:
        log(str(last))