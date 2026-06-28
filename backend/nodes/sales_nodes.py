from config.state import AgentState
from dotenv import load_dotenv
load_dotenv()
from schema import CompanyResearchOutput

from agents import SalesAgent

sales_agent = SalesAgent(single_message=True,structured_output_schema=CompanyResearchOutput)

def sales_agent_node(state: AgentState) -> AgentState:
    """The sales agent node. It invokes the sales agent with the given messages."""
    
    res = sales_agent.invoke_structured(
        research_analysis=state["research_analysis"],
        product_description=state["product_description"],
    )    
    
    return {"sales_evaluation": res}
