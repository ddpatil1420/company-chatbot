from dotenv import load_dotenv
from groq import Groq
import os
from app.services.retriever import retrieve_docs

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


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
