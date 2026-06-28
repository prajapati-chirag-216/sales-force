import truststore
truststore.inject_into_ssl()
import json
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from pydantic import BaseModel
from dotenv import load_dotenv
from graph import graph
load_dotenv()

from config.nodes import (
    RESEARCH_AGENT_NODE,
    RESEARCH_AGENT_TOOLS_NODE,
    SALES_AGENT_NODE,
)
from logger import log_event

class AgentRequest(BaseModel):
    company_details: str
    product_description: str


app = FastAPI(title="Sales Force Agent API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def _get_user_prompt(company_details: str) -> str:
    return f"""
Research this company:

{company_details}
"""


def _summarize_node(node_name: str) -> str:
    if node_name == RESEARCH_AGENT_NODE:
        return "The research agent is analyzing the company context and gathering evidence."
    if node_name == RESEARCH_AGENT_TOOLS_NODE:
        return "The research tools are running to fetch supporting information from the web."
    if node_name == SALES_AGENT_NODE:
        return "The sales agent is turning the research into a final evaluation."
    return f"The agent finished the {node_name} step."


def _serialize_node_output(node_name: str, node_state: dict) -> dict:
    payload = {
        "node": node_name,
        "message": _summarize_node(node_name),
    }

    if "research_analysis" in node_state and node_state.get("research_analysis"):
        payload["research_analysis"] = node_state["research_analysis"]

    if "sales_evaluation" in node_state and node_state.get("sales_evaluation"):
        payload["sales_evaluation"] = node_state["sales_evaluation"].model_dump()

    if node_state.get("messages"):
        last_message = node_state["messages"][-1]
        payload["last_message"] = {
            "type": last_message.__class__.__name__,
            "content": getattr(last_message, "content", None),
        }

    return payload

@app.post("/agent/run")
def run_agent(request: AgentRequest):
    def event_stream():
        try:
            yield "event: start\ndata: {\"status\":\"started\"}\n\n"

            user_input = _get_user_prompt(request.company_details)
            state = {
                "messages": [HumanMessage(content=user_input)],
                "product_description": request.product_description,
            }

            final_sales_evaluation = None

            for event in graph.stream(state):
                for node_name, node_state in event.items():
                    log_event(node_name, node_state)
                    payload = _serialize_node_output(node_name, node_state)
                    yield f"event: thinking\ndata: {json.dumps(payload)}\n\n"

                    if "sales_evaluation" in node_state:
                        final_sales_evaluation = node_state["sales_evaluation"]

            if final_sales_evaluation is not None:
                yield "event: done\ndata: {\"status\":\"completed\",\"result\": " + json.dumps(final_sales_evaluation.model_dump()) + "}\n\n"
            else:
                yield "event: done\ndata: {\"status\":\"completed\",\"result\": null}\n\n"
        except Exception as exc:  
            yield f"event: error\ndata: {json.dumps({'status':'error','message': str(exc)})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


import uvicorn

uvicorn.run(app, host="0.0.0.0", port=8080)