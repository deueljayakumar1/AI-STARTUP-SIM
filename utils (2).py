"""
agents/market.py

MARKET RESEARCH AGENT
----------------------
Role: Deepens the Founder Agent's thesis with market sizing, trends,
      segments, competitor analysis, and risks.

Expected input:
    idea (str): the raw startup idea.
    previous_outputs (dict): must contain key "founder" -> FounderOutput dict.

Expected output (dict matching shared.schemas.MarketOutput):
    {
      "market_size": str,
      "growth_trends": [str, ...],
      "target_segments": [str, ...],
      "competitor_analysis": [str, ...],
      "market_risks": [str, ...],
      "go_to_market_signal": str
    }
"""

from typing import Any, Dict, Optional

from swarm import Agent

from shared.prompts import MARKET_INSTRUCTIONS
from shared.schemas import MarketOutput
from shared.utils import get_logger, run_swarm_agent

AGENT_NAME = "Market Research Agent"
AGENT_ROLE = "Market analyst — sizes the market, spots trends, analyzes competitors"
MODEL = "gpt-4o"

log = get_logger("agent.market")


def create_market_agent(model: str = MODEL) -> Agent:
    """Factory that builds the OpenSwarm-compatible Market Research Agent."""
    return Agent(
        name=AGENT_NAME,
        model=model,
        instructions=MARKET_INSTRUCTIONS,
    )


def run_market_agent(
    client,
    idea: str,
    previous_outputs: Optional[Dict[str, Any]] = None,
    agent: Optional[Agent] = None,
) -> Dict[str, Any]:
    """
    Runs the Market Research Agent and returns validated JSON output.

    Args:
        client: a swarm.Swarm() instance.
        idea: the raw startup idea string.
        previous_outputs: dict, expected to contain {"founder": {...}}.
        agent: optional pre-built Agent.

    Returns:
        dict matching shared.schemas.MarketOutput
    """
    agent = agent or create_market_agent()
    try:
        return run_swarm_agent(
            client=client,
            agent=agent,
            idea=idea,
            previous_outputs=previous_outputs or {},
            schema=MarketOutput,
            agent_label="market",
        )
    except Exception:
        log.exception("Market Research Agent run failed.")
        raise


if __name__ == "__main__":
    # Quick standalone smoke test: `python -m agents.market`
    from swarm import Swarm

    test_client = Swarm()
    fake_founder_output = {
        "problem": "People waste food and time deciding what to cook.",
        "vision": "A world where no fridge ingredient goes to waste.",
        "target_audience": "Busy home cooks aged 25-45",
        "usp": "AI meal plans generated directly from a fridge photo",
        "market": "Consumer food-tech / meal planning apps",
        "competitors": ["Mealime", "Paprika", "SuperCook"],
        "swot": {
            "strengths": ["Simple UX"],
            "weaknesses": ["No initial user base"],
            "opportunities": ["Rising food waste awareness"],
            "threats": ["Big players entering the space"],
        },
        "market_opportunity": "Growing interest in sustainability and AI-personalization.",
    }
    result = run_market_agent(
        test_client,
        "An AI app that plans weekly meals based on your fridge contents.",
        previous_outputs={"founder": fake_founder_output},
    )
    print(result)
