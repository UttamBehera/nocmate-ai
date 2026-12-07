import json
import logging
import os
from typing import Any

from anthropic import Anthropic, AnthropicError

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "claude-haiku-4-5-20251001"


def diagnose_with_claude(
    title: str,
    severity: str,
    affected_system: str,
    symptoms: list[str],
) -> dict[str, Any] | None:
    """Return a validated Claude diagnosis, or None to trigger fallback."""

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None

    prompt = {
        "title": title,
        "severity": severity,
        "affected_system": affected_system,
        "symptoms": symptoms,
    }

    try:
        client = Anthropic(api_key=api_key, max_retries=1, timeout=20.0)
        response = client.messages.create(
            model=os.getenv("ANTHROPIC_MODEL", DEFAULT_MODEL),
            max_tokens=700,
            system=(
                "You are NOCMate AI, an assistant for data-center operations. "
                "Analyze incidents conservatively. Never claim a root cause is "
                "confirmed without evidence. Recommend safe diagnostic checks. "
                "Never execute actions, issue commands to systems, or claim "
                "automation was performed. Return only valid JSON with these "
                "keys: assessment (string), possible_causes (array of strings), "
                "recommended_checks (array of strings), escalation (string). "
                "Keep the answer concise. For critical incidents, recommend "
                "immediate escalation through the approved incident process."
            ),
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Analyze this incident and return the required JSON:\n"
                        + json.dumps(prompt, ensure_ascii=True)
                    ),
                }
            ],
        )

        text = next(
            (
                block.text
                for block in response.content
                if getattr(block, "type", None) == "text"
            ),
            "",
        ).strip()

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            start, end = text.find("{"), text.rfind("}")
            if start < 0 or end <= start:
                return None
            data = json.loads(text[start : end + 1])

        if not isinstance(data, dict):
            return None

        assessment = data.get("assessment")
        causes = data.get("possible_causes")
        checks = data.get("recommended_checks")
        escalation = data.get("escalation")

        if (
            not isinstance(assessment, str)
            or not isinstance(causes, list)
            or not all(isinstance(item, str) for item in causes)
            or not isinstance(checks, list)
            or not all(isinstance(item, str) for item in checks)
            or not isinstance(escalation, str)
        ):
            return None

        if not assessment or not causes or not checks or not escalation:
            return None

        return {
            "incident": {
                "title": title,
                "severity": severity,
                "affected_system": affected_system,
            },
            "assessment": assessment,
            "possible_causes": causes[:5],
            "recommended_checks": checks[:7],
            "escalation": escalation,
            "automation_performed": False,
        }

    except (AnthropicError, ValueError) as exc:
        # Do not log credentials or the complete exception payload.
        logger.warning(
            "Claude diagnosis failed (%s); using rule-based fallback.",
            type(exc).__name__,
        )
        return None
