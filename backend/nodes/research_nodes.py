from config.state import AgentState
from dotenv import load_dotenv
load_dotenv()

from agents import ResearchAgent
from tools import web_search, webpage_reader

research_agent_tools = [web_search, webpage_reader]
research_agent = ResearchAgent(tools = research_agent_tools)

def research_agent_node(state: AgentState) -> AgentState:
    """The research agent node."""

    res = research_agent.invoke(messages=state["messages"])

    update = {
        "messages": [res],
    }

    if not res.tool_calls:
        update["research_analysis"] = res.content

    return update