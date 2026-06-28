import truststore
from logger import log_event

truststore.inject_into_ssl()

from backend.example import OUR_PRODUCT
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import ToolNode
from config.nodes import (TOOLS, RESEARCH_AGENT_NODE, RESEARCH_AGENT_TOOLS_NODE, SALES_AGENT_NODE, STRUCTURED_SALES_AGENT_NODE)
from langgraph.prebuilt import tools_condition

from config.state import AgentState
from nodes.research_nodes import research_agent_node,research_agent_tools
from nodes.sales_nodes import sales_agent_node
graph = StateGraph(AgentState)

graph.add_node(RESEARCH_AGENT_NODE, research_agent_node)
graph.add_node(SALES_AGENT_NODE, sales_agent_node)
graph.add_node(RESEARCH_AGENT_TOOLS_NODE, ToolNode(tools = research_agent_tools))

graph.add_edge(START, RESEARCH_AGENT_NODE)
graph.add_conditional_edges(RESEARCH_AGENT_NODE, tools_condition, {TOOLS: RESEARCH_AGENT_TOOLS_NODE, END: SALES_AGENT_NODE})
graph.add_edge(RESEARCH_AGENT_TOOLS_NODE, RESEARCH_AGENT_NODE)
graph.add_edge(SALES_AGENT_NODE, END)

builder = graph.compile()

user_input = f"""
Research this company:

https://frenchcrown.in/

"""
# result = builder.invoke({"messages": [HumanMessage(content=user_input)]})

state = {
    "messages": [HumanMessage(content=user_input)],
    "product_description": OUR_PRODUCT
}

final_sales_evaluation = None

for event in builder.stream(state):

    for node_name, node_state in event.items():

        log_event(node_name, node_state)

        if "sales_evaluation" in node_state:
            final_sales_evaluation = node_state["sales_evaluation"]

if final_sales_evaluation is not None:
    print("\nFinal sales evaluation output:")
    print(final_sales_evaluation.model_dump_json(indent=2))
else:
    print("No sales evaluation was produced.")

print("Finished")