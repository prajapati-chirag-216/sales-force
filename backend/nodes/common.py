
from config.state import AgentState
from config.nodes import CONTINUE
from langgraph.graph import END
from langchain_core.messages import HumanMessage

def tool_executor(state: AgentState) -> AgentState:
    """ A simple condition that checks if the last message from the model contains a specific keyword. """
    last_message = state["messages"][-1]
    
    if not last_message.tool_calls:
        return END
    return CONTINUE
