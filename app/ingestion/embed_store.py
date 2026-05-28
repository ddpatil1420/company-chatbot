import uuid
from app.services.embeddings import get_embedding
from app.services.pinecone_clinet import index


def ingest(docs, doc_type: str, doc_id: str = None):
    vectors = []

    for d in docs:
        # If doc_id is provided, use it. Otherwise, generate a unique UUID string.
        vector_id = doc_id if doc_id else str(uuid.uuid4())

        vectors.append({
            "id": vector_id,
            "values": get_embedding(d),
            "metadata": {
                "text": d,
                "type": doc_type
            }
        })

    index.upsert(vectors=vectors)
