import sys

from dotenv import load_dotenv
from groq import Groq
import os

from app.services.jd_parser import clean

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def detect_intent(text: str):
    system_prompt = (
        "You are an intent classification assistant for a job interview chatbot.\n"
        "Analyze the user's input text and classify it into one of two categories:\n\n"
        "1. 'policy': Choose this if the user is asking a question, seeking clarification, "
        "inquiring about company guidelines, salary, work culture, or job details.\n"
        "2. 'answer': Choose this if the user is answering a question, providing an interview response, "
        "or giving an active confirmation (like 'Yes', 'No', or providing a number).\n\n"
        "Output ONLY a valid JSON object with a single key 'intent' set to either 'policy' or 'answer'."
    )

    user_prompt = f"User Text to classify: {text}"

    try:
        res = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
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
