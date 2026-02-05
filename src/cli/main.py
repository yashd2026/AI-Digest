import sys
from pathlib import Path
import asyncio
# Project root on path so "src" package is found (avoids clash with installed "services" pkg)
_root = Path(__file__).resolve().parent.parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from src.services.logger import logger
from src.services.config import settings
from src.services.schema import create_tables
from src.services.repositories import insert_item, fetch_items
from src.models.item import IngestedItem
from src.tools.ingestion import run_ingestion
from datetime import datetime
from src.workflows.genai_news import run_genai_prefilter, run_genai_evaluation
from src.workflows.genai_clusters import run_genai_clustering
from src.workflows.genai_digest import run_genai_digest
from src.workflows.telegram_delivery import deliver_telegram_digest
def main():
    import time
    start = time.time()
    
    logger.info("=" * 40)
    logger.info("GENAI DIGEST PIPELINE")
    logger.info("=" * 40)
    
    # Phase 1: Setup
    logger.info("[Phase 1/5] Setting up database...")
    create_tables()
    
    # Phase 2: Ingestion
    logger.info("[Phase 2/5] Ingesting news from sources...")
    run_ingestion(hours=24)
    
    # Phase 3: Filtering & Evaluation
    logger.info("[Phase 3/5] Filtering & evaluating items...")
    filtered = run_genai_prefilter()
    run_genai_evaluation(filtered)
    
    # Phase 4: Digest Generation
    logger.info("[Phase 4/5] Generating digest summaries...")
    from src.workflows.genai_digest import run_simple_digest
    run_simple_digest()
    
    # Phase 5: Telegram Delivery
    logger.info("[Phase 5/5] Sending to Telegram...")
    asyncio.run(deliver_telegram_digest())
    
    elapsed = int(time.time() - start)
    mins, secs = divmod(elapsed, 60)
    logger.info("=" * 40)
    logger.info(f"PIPELINE COMPLETE in {mins}m {secs}s ✅")
    logger.info("=" * 40)

    
    

if __name__ == "__main__":
    main()