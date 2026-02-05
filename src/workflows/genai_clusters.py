from ..services.repositories import (
    fetch_kept_genai_items,
    insert_cluster
)
from ..tools.deduplicator import build_clusters
from ..services.logger import logger

def run_genai_clustering():
    logger.info("Running GENAI_NEWS clustering...")

    rows = fetch_kept_genai_items()

    if not rows:
        logger.info("No kept items to cluster")
        return []

    clusters = build_clusters(rows)

    for idx, cluster in enumerate(clusters):
        insert_cluster(f"cluster_{idx}", cluster)

    logger.info("Clustering complete ✅")
    return clusters
