from pinecone import Pinecone, ServerlessSpec

from app.core.config import INDEX_NAME, PINECONE_API_KEY, PINECONE_CLOUD, PINECONE_REGION

pc = Pinecone(api_key=PINECONE_API_KEY)


if INDEX_NAME not in [i.name for i in pc.list_indexes()]:
    pc.create_index(
        name=INDEX_NAME,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(
            cloud=PINECONE_CLOUD,
            region=PINECONE_REGION
        )
    )

index = pc.Index(INDEX_NAME)
