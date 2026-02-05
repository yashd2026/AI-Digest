import faiss
import json
import numpy as np
from ..services.logger import logger
from ..services.embedding_client import EmbeddingClient

SIMILARITY_THRESHOLD = 0.85  # cosine similarity

embedder = EmbeddingClient()

def build_clusters(rows):
    logger.info("Building FAISS index for deduplication...")

    texts = []
    item_ids = []

    for row in rows:
        meta = json.loads(row["metadata"])
        text = f"{row['title']} {meta.get('why_it_matters','')} {row['content'] or ''}"
        texts.append(text)
        item_ids.append(row["id"])

    embeddings = [embedder.embed(t) for t in texts]
    vectors = np.array(embeddings).astype("float32")

    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    clusters = []
    visited = set()

    for i, vec in enumerate(vectors):
        if i in visited:
            continue

        scores, indices = index.search(vec.reshape(1, -1), k=5)

        cluster = []
        for score, idx in zip(scores[0], indices[0]):
            if score >= SIMILARITY_THRESHOLD:
                cluster.append(item_ids[idx])
                visited.add(idx)

        clusters.append(cluster)

    logger.info(f"Created {len(clusters)} clusters")
    return clusters
