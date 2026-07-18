"""
shared/utils.py

Reusable helpers shared by every agent:
- logging setup
- safe JSON parsing (LLMs sometimes wrap JSON in markdown fences)
- a single generic function to run any OpenSwarm agent and get validated JSON back
- context formatting so every agent gets the idea + prior outputs consistently

Keeping this logic in ONE place means agents/*.py stay tiny and duplicate
nothing.
"""

import json
import logging
from typing import Any, Dict, Optional, Type

from pydantic import BaseModel, ValidationError

from shared.prompts import CONTEXT_TEMPLATE

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)


def get_logger(name: str) -> logging.Logger:
    """Return a module-scoped logger. Call once per agent file."""
    return logging.getLogger(name)


log = get_logger("shared.utils")


# ---------------------------------------------------------------------------
# JSON parsing
# ---------------------------------------------------------------------------
def safe_json_parse(raw_text: str) -> Dict[str, Any]:
    """
    Parse LLM output into a dict, tolerating common formatting slip-ups
    (markdown fences, leading/trailing whitespace or commentary).

    Raises ValueError if no valid JSON object can be found.
    """
    text = raw_text.strip()

    # Strip markdown code fences like ```json ... ``` or ``` ... ```
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()

    # If there's stray text around the JSON object, grab the outermost braces
    if not text.startswith("{"):
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            text = text[start : end + 1]

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not parse JSON from LLM output: {exc}\nRaw text: {raw_text}")


# ---------------------------------------------------------------------------
# Context formatting (used by every agent to build the user message)
# ---------------------------------------------------------------------------
def build_context_message(idea: str, previous_outputs: Optional[Dict[str, Any]] = None) -> str:
    """
    Build the user-facing message sent to an agent: the original idea plus
    every prior agent's JSON output, so each agent has full context.
    """
    previous_outputs = previous_outputs or {}
    return CONTEXT_TEMPLATE.format(
        idea=idea.strip(),
        previous_outputs=json.dumps(previous_outputs, indent=2),
    )


# ---------------------------------------------------------------------------
# Generic OpenSwarm runner
# ---------------------------------------------------------------------------
def run_swarm_agent(
    client,
    agent,
    idea: str,
    previous_outputs: Optional[Dict[str, Any]] = None,
    schema: Optional[Type[BaseModel]] = None,
    agent_label: str = "agent",
) -> Dict[str, Any]:
    """
    Runs a single OpenSwarm `agent` with the standard context payload, parses
    the JSON response, and (optionally) validates it against a Pydantic schema.

    Args:
        client: swarm.Swarm instance (created once by the caller/orchestrator).
        agent: swarm.Agent instance to run.
        idea: the original startup idea (string).
        previous_outputs: dict of all prior agent outputs so far.
        schema: optional Pydantic model class to validate the result against.
        agent_label: used for logging only.

    Returns:
        A plain dict (JSON) representing this agent's output.

    Raises:
        RuntimeError if the LLM call fails or output can't be parsed/validated.
    """
    logger = get_logger(f"agent.{agent_label}")
    user_message = build_context_message(idea, previous_outputs)

    logger.info("Running %s agent...", agent_label)
    try:
        response = client.run(
            agent=agent,
            messages=[{"role": "user", "content": user_message}],
        )
        raw_output = response.messages[-1]["content"]
    except Exception as exc:  # noqa: BLE001 - want to catch any SDK/network error here
        logger.exception("LLM call failed for %s agent", agent_label)
        raise RuntimeError(f"{agent_label} agent failed to get a response: {exc}") from exc

    try:
        parsed = safe_json_parse(raw_output)
    except ValueError as exc:
        logger.exception("JSON parsing failed for %s agent", agent_label)
        raise RuntimeError(f"{agent_label} agent returned invalid JSON: {exc}") from exc

    if schema is not None:
        try:
            validated = schema(**parsed)
            parsed = validated.model_dump()
        except ValidationError as exc:
            logger.exception("Schema validation failed for %s agent", agent_label)
            raise RuntimeError(f"{agent_label} agent output failed schema validation: {exc}") from exc

    logger.info("%s agent completed successfully.", agent_label)
    return parsed
