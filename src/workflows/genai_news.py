from src.services.repositories import fetch_items_for_filtering
from src.services.config import settings
from src.tools.prefilter import prefilter_genai_news
from src.services.logger import logger
from src.workflows.genai_evaluator import evaluate_item
from src.services.repositories import insert_evaluation

def run_genai_prefilter():
    items = fetch_items_for_filtering(hours=24)
    filtered = prefilter_genai_news(items)
    logger.info(f"  → Prefilter: {len(items)} → {len(filtered)} items")
    return filtered


def run_genai_evaluation(items):
    cap = getattr(settings, "GENAI_MAX_ITEMS_TO_EVALUATE", 8)
    to_eval = items[:cap]

    kept = 0
    for item in to_eval:
        evaluation = evaluate_item(item)
        if not evaluation or item.id is None:
            continue
        insert_evaluation(item.id, "GENAI_NEWS", evaluation)
        if evaluation.decision == "keep":
            kept += 1

    logger.info(f"  → Evaluated {len(to_eval)} items, kept {kept}")

