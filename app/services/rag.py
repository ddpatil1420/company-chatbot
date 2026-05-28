from groq import Groq

from app.core.config import GROQ_API_KEY
from app.services.retriever import retrieve_docs

client = Groq(api_key=GROQ_API_KEY)


def policy_qa(query: str):
    docs = retrieve_docs(query)
    context = "\n".join(docs)

    prompt = f"""
Answer using context only.

Context:
{context}

Question:
{query}
"""

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    return res.choices[0].message.content
