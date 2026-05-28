from app.services.pinecone_clinet import index
from app.services.embeddings import get_embedding


def retrieve_docs(query: str, doc_type: str = "company_policy", top_k: int = 3):
    vector = get_embedding(query)

    results = index.query(
        vector=vector,
        top_k=top_k,
        include_metadata=True,
        filter={"type": doc_type}
    )

    return [m["metadata"]["text"] for m in results["matches"]]
