import sys
from groq import Groq

from app.core.config import GROQ_API_KEY
from app.core.prompts import SYSTEM_PROMPT_FOR_INTENT
from app.services.jd_parser import clean

client = Groq(api_key=GROQ_API_KEY)


def detect_intent(text: str):
    user_prompt = f"User Text to classify: {text}"

    try:
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_FOR_INTENT},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0,
            response_format={"type": "json_object"}
        )

        parsed_data = clean(res.choices[0].message.content)
        return parsed_data.get("intent", "answer")
    except Exception as e:
        print(f"⚠️ Intent classification failed: {e}", file=sys.stderr)
        return "answer"
