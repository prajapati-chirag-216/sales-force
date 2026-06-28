from pydantic import Field
from langgraph.graph import MessagesState
from schema import CompanyResearchOutput

class AgentState(MessagesState):
    research_analysis: str = Field(
        default=None,
        description="The detailed research analysis in markdown produced by the research agent."
    )

    # research_rounds: int = Field(
    #     default=0,
    #     description="Number of research iterations completed so far."
    # )

    product_description: str = Field(
        default=None,
        description="The product description provided by the user."
    )
    
    sales_evaluation: CompanyResearchOutput