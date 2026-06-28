from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CompanyOverview(StrictBaseModel):
    name: str = Field(..., description="Official name of the company.")
    website: str = Field(..., description="Primary official website of the company.")
    industry: str = Field(..., description="Primary industry or business sector in which the company operates.")
    headquarters: str = Field(..., description="City, state, or country where the company is headquartered.")
    founded: Optional[str] = Field(
        default=None,
        description="Founding year or founding date if available; otherwise 'Unknown'."
    )
    geographic_reach: Optional[str] = Field(
        default=None,
        description="Countries, regions, or markets where the company actively operates."
    )
    size_signals: List[str] = Field(
        default_factory=list,
        description="Observable indicators of company size such as employee count, funding, revenue estimates, customer base, offices, warehouses, or global presence."
    )
    business_model: str = Field(
        ...,
        description="How the company generates revenue (e.g. B2B SaaS, D2C e-commerce, Marketplace, Enterprise Software)."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="URLs or source references supporting the company overview."
    )


class TargetCustomers(StrictBaseModel):
    primary: str = Field(
        ...,
        description="Primary customer type served by the company."
    )
    segments: List[str] = Field(
        default_factory=list,
        description="Major customer segments, industries, or buyer personas."
    )
    geographies: List[str] = Field(
        default_factory=list,
        description="Main geographic markets or countries served."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Source URLs supporting the customer information."
    )


class B2BAssessment(StrictBaseModel):
    model_type: str = Field(
        ...,
        description="Business model classification such as B2B, B2C, B2B2C, Marketplace, Hybrid, etc."
    )
    b2b_elements: str = Field(
        ...,
        description="Evidence indicating enterprise offerings, wholesale business, partnerships, APIs, reseller programs, or other B2B characteristics."
    )
    relevance_for_us: str = Field(
        ...,
        description="Brief explanation of why this company's business model is relevant to our product."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Supporting source URLs."
    )


class Reasoning(StrictBaseModel):
    industry_fit: str = Field(
        ...,
        description="Why the company's industry aligns or does not align with our product."
    )
    company_size_fit: str = Field(
        ...,
        description="Assessment of whether the company's scale makes it an appropriate target."
    )
    business_model_fit: str = Field(
        ...,
        description="Assessment of how well the company's business model aligns with our solution."
    )
    target_customer_fit: str = Field(
        ...,
        description="Explanation of how the company's customers relate to the value our product delivers."
    )
    pain_point_alignment: List[str] = Field(
        default_factory=list,
        description="Operational challenges or business problems identified from the research that our product could solve."
    )
    reasons_not_10: List[str] = Field(
        default_factory=list,
        description="Reasons preventing the company from receiving a perfect fit score."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Supporting citations for the reasoning (urls)."
    )


class Opportunity(StrictBaseModel):
    area: str = Field(
        ...,
        description="Business area where our product can create value (e.g. Customer Support, Sales Automation, Knowledge Base)."
    )
    description: str = Field(
        ...,
        description="Description of the identified opportunity."
    )
    concrete_use_cases: List[str] = Field(
        default_factory=list,
        description="Specific use cases demonstrating how our product could be applied."
    )
    value: str = Field(
        ...,
        description="Expected business value such as cost reduction, faster support, increased sales, or improved productivity."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Evidence supporting this opportunity (urls)."
    )


class Risk(StrictBaseModel):
    type: str = Field(
        ...,
        description="Category of the identified risk or objection."
    )
    description: str = Field(
        ...,
        description="Explanation of the risk or adoption challenge."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Supporting citations (urls)."
    )


class RecommendedSalesPitch(StrictBaseModel):
    core_message: str = Field(
        ...,
        description="Primary sales message tailored specifically for this company."
    )
    positioning: List[str] = Field(
        default_factory=list,
        description="Key positioning statements explaining how our product should be presented."
    )
    value_drivers: List[str] = Field(
        default_factory=list,
        description="Primary business benefits that should resonate with this company."
    )
    differentiation: List[str] = Field(
        default_factory=list,
        description="Reasons our solution stands out compared to alternative approaches."
    )
    suggested_entry_point: str = Field(
        ...,
        description="Recommended first conversation topic, pilot project, or initial deployment area."
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Supporting evidence for the sales recommendations (urls)."
    )


class CompanyResearchOutput(StrictBaseModel):
    company_overview: CompanyOverview = Field(
        ...,
        description="General information describing the company."
    )
    key_products_or_services: List[str] = Field(
        default_factory=list,
        description="Main products or services offered by the company."
    )
    target_customers: TargetCustomers = Field(
        ...,
        description="Summary of the company's target customer profile."
    )
    b2b_assessment: B2BAssessment = Field(
        ...,
        description="Assessment of the company's business model and enterprise relevance."
    )
    fit_score: int = Field(
        ...,
        ge=0,
        le=10,
        description="Overall prospect fit score from 0 (poor fit) to 10 (excellent fit) based on the research."
    )
    reasoning: Reasoning = Field(
        ...,
        description="Detailed explanation supporting the assigned fit score."
    )
    opportunities: List[Opportunity] = Field(
        default_factory=list,
        description="Potential opportunities where our product could deliver measurable value."
    )
    risks: List[Risk] = Field(
        default_factory=list,
        description="Potential risks, objections, or adoption challenges."
    )
    recommended_sales_pitch: RecommendedSalesPitch = Field(
        ...,
        description="Recommended messaging and sales strategy tailored to this company."
    )
    personalized_sales_questions: List[str] = Field(
        default_factory=list,
        description="Discovery questions that a salesperson should ask during the first meeting with the prospect."
    )