import sys

from app.core.prompts import SYSTEM_PROMPT_FOR_INTENT
from app.services.jd_parser import clean


def detect_intent(text: str, client):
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
