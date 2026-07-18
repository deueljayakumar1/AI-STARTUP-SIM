"""
shared/schemas.py

Pydantic models that define the EXACT JSON shape every agent must return.
The backend/frontend teammates can import these models to validate data
without needing to know anything about prompts or LLM internals.
"""

from typing import List
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Founder Agent
# ---------------------------------------------------------------------------
class SWOT(BaseModel):
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    opportunities: List[str] = Field(default_factory=list)
    threats: List[str] = Field(default_factory=list)


class FounderOutput(BaseModel):
    problem: str
    vision: str
    target_audience: str
    usp: str  # Unique Selling Proposition
    market: str
    competitors: List[str] = Field(default_factory=list)
    swot: SWOT
    market_opportunity: str


# ---------------------------------------------------------------------------
# Market Research Agent
# ---------------------------------------------------------------------------
class MarketOutput(BaseModel):
    market_size: str
    growth_trends: List[str] = Field(default_factory=list)
    target_segments: List[str] = Field(default_factory=list)
    competitor_analysis: List[str] = Field(default_factory=list)
    market_risks: List[str] = Field(default_factory=list)
    go_to_market_signal: str


# ---------------------------------------------------------------------------
# CTO Agent
# ---------------------------------------------------------------------------
class CTOOutput(BaseModel):
    frontend: str
    backend: str
    database: str
    cloud: str
    architecture: str
    key_technical_risks: List[str] = Field(default_factory=list)
    mvp_scope: str


# ---------------------------------------------------------------------------
# Marketing Agent
# ---------------------------------------------------------------------------
class MarketingOutput(BaseModel):
    launch_plan: str
    seo: List[str] = Field(default_factory=list)
    social_media: List[str] = Field(default_factory=list)
    customer_acquisition: List[str] = Field(default_factory=list)
    key_metrics_to_track: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Summary Agent
# ---------------------------------------------------------------------------
class StartupBlueprint(BaseModel):
    idea: str
    founder: FounderOutput
    market: MarketOutput
    cto: CTOOutput
    marketing: MarketingOutput
    executive_summary: str
    next_steps: List[str] = Field(default_factory=list)
