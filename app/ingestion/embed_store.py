import uuid
from app.services.embeddings import get_embedding
from app.services.pinecone_clinet import index


def ingest(docs):
    vectors = []

    for d in docs:
        vectors.append({
            "id": str(uuid.uuid4()),
            "values": get_embedding(d),
            "metadata": {"text": d}
        })

    index.upsert(vectors=vectors)
