from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


from config.nodes import (
    RESEARCH_AGENT_NODE,
    RESEARCH_AGENT_TOOLS_NODE,
    SALES_AGENT_NODE,
    TOOLS,
)
from config.state import AgentState
from nodes.research_nodes import research_agent_node, research_agent_tools
from nodes.sales_nodes import sales_agent_node

def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node(RESEARCH_AGENT_NODE, research_agent_node)
    graph.add_node(SALES_AGENT_NODE, sales_agent_node)
    graph.add_node(RESEARCH_AGENT_TOOLS_NODE, ToolNode(tools=research_agent_tools))

    graph.add_edge(START, RESEARCH_AGENT_NODE)
    graph.add_conditional_edges(
        RESEARCH_AGENT_NODE,
        tools_condition,
        {TOOLS: RESEARCH_AGENT_TOOLS_NODE, END: SALES_AGENT_NODE},
    )
    graph.add_edge(RESEARCH_AGENT_TOOLS_NODE, RESEARCH_AGENT_NODE)
    graph.add_edge(SALES_AGENT_NODE, END)
    return graph.compile()


graph = build_graph()
