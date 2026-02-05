import json
import re
from ..services.llm_client import LLMClient
from ..models.evaluation import GenAINewsEvaluation
from ..services.logger import logger
from .prompts import GENAI_NEWS_PROMPT

llm = LLMClient()


def _extract_json(text: str) -> str:
    """Extract JSON object from LLM output, stripping markdown and preamble."""
    if not text or not text.strip():
        return ""
    text = text.strip()
    # Remove ```json ... ``` or ``` ... ```
    m = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if m:
        text = m.group(1).strip()
    # If text doesn't start with {, find the JSON object
    if not text.startswith("{"):
        idx = text.find("{")
        if idx != -1:
            # Find matching closing brace
            depth = 0
            for i, c in enumerate(text[idx:], start=idx):
                if c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        return text[idx : i + 1]
            return text[idx:]  # Return from { to end if no match
        return ""
    return text


def evaluate_item(item):
    prompt = GENAI_NEWS_PROMPT.format(
        title=item.title,
        content=item.content or ""
    )

    raw_output = llm.evaluate(prompt)
    json_str = _extract_json(raw_output or "")
    if not json_str:
        logger.error("Invalid LLM output: empty response")
        return None

    try:
        parsed = json.loads(json_str)
        evaluation = GenAINewsEvaluation(**parsed)
        return evaluation
    except Exception as e:
        logger.error("Invalid LLM output: %s", e)
        logger.debug("Raw: %s", raw_output[:500] if raw_output else "")
        return None
