from app.ingestion.load_policy import load_policy
from app.ingestion.embed_store import ingest

docs = load_policy()
ingest(docs)

print("done")
