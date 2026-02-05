from src.services.llm_client import LLMClient
from src.services.logger import logger
from src.workflows.summarize_prompts import GENAI_SUMMARY_PROMPT

llm = LLMClient()

def summarize_item(item):
    prompt = GENAI_SUMMARY_PROMPT.format(
        title=item["title"],
        content=item["content"] or ""
    )

    summary = llm.evaluate(prompt)

    return summary.strip()
