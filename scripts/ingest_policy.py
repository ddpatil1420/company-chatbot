from app.ingestion.load_policy import load_policy
from app.ingestion.load_jd import load_jd
from app.ingestion.embed_store import ingest

# 1. Ingest Policy (Leaves single_id as None, so it auto-generates random UUIDs for chunks)
policy_docs = load_policy()
ingest(policy_docs, doc_type="policy", doc_id="company_policy")

# 2. Ingest JD with your specific single ID
jd_docs = load_jd()
ingest(jd_docs, doc_type="job_description", doc_id="fullstack_developer")

print("🔄 All documents ingested successfully!")
