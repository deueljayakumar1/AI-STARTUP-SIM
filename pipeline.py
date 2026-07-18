"""
agents/marketing.py

MARKETING AGENT
----------------
Role: Produces a launch-ready go-to-market plan (launch plan, SEO, social
      media, customer acquisition, KPIs).

Expected input:
    idea (str): the raw startup idea.
    previous_outputs (dict): should contain "founder", "market", "cto" keys.

Expected output (dict matching shared.schemas.MarketingOutput):
    {
      "launch_plan": str,
      "seo": [str, ...],
      "social_media": [str, ...],
      "customer_acquisition": [str, ...],
      "key_metrics_to_track": [str, ...]
    }
"""

from typing import Any, Dict, Optional

from swarm import Agent

from shared.prompts import MARKETING_INSTRUCTIONS
from shared.schemas import MarketingOutput
from shared.utils import get_logger, run_swarm_agent

AGENT_NAME = "Marketing Agent"
AGENT_ROLE = "Growth marketer — builds the launch plan, SEO, social, and acquisition strategy"
MODEL = "gpt-4o"

log = get_logger("agent.marketing")


def create_marketing_agent(model: str = MODEL) -> Agent:
    """Factory that builds the OpenSwarm-compatible Marketing Agent."""
    return Agent(
        name=AGENT_NAME,
        model=model,
        instructions=MARKETING_INSTRUCTIONS,
    )


def run_marketing_agent(
    client,
    idea: str,
    previous_outputs: Optional[Dict[str, Any]] = None,
    agent: Optional[Agent] = None,
) -> Dict[str, Any]:
    """
    Runs the Marketing Agent and returns validated JSON output.

    Args:
        client: a swarm.Swarm() instance.
        idea: the raw startup idea string.
        previous_outputs: dict, expected to contain founder/market/cto outputs.
        agent: optional pre-built Agent.

    Returns:
        dict matching shared.schemas.MarketingOutput
    """
    agent = agent or create_marketing_agent()
    try:
        return run_swarm_agent(
            client=client,
            agent=agent,
            idea=idea,
            previous_outputs=previous_outputs or {},
            schema=MarketingOutput,
            agent_label="marketing",
        )
    except Exception:
        log.exception("Marketing Agent run failed.")
        raise


if __name__ == "__main__":
    # Quick standalone smoke test: `python -m agents.marketing`
    from swarm import Swarm

    test_client = Swarm()
    result = run_marketing_agent(
        test_client,
        "An AI app that plans weekly meals based on your fridge contents.",
        previous_outputs={"founder": {}, "market": {}, "cto": {}},
    )
    print(result)
