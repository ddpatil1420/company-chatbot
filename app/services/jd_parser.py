import sys
import json
import re
from groq import Groq

from app.core.config import GROQ_API_KEY
from app.core.prompts import SYSTEM_PROMPT_FOR_GENERATE, SYSTEM_PROMPT_FOR_EXTRACT

client = Groq(api_key=GROQ_API_KEY)


def clean(text):
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\}|\[.*\])", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass
        raise ValueError(f"Failed to parse LLM response as JSON. Raw text was: {text}")


def extract(jd):
    user_prompt = f"Job Description:\n{jd}"

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_FOR_EXTRACT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    raw_content = res.choices[0].message.content
    print(f"🔍 DEBUG [extract raw output]: {raw_content}")  # Check your console for this!
    return clean(raw_content)


def gen(info):
    skills = info.get('skills', [])
    location = info.get('location', 'Not specified')

    user_prompt = f"Primary Technical Skills: {skills}\nSecondary Location Constraint: {location}"

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_FOR_GENERATE},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.1,  # Kept very low to force strict compliance with the priority order
        response_format={"type": "json_object"}
    )

    raw_content = res.choices[0].message.content
    parsed_json = clean(raw_content)
    return parsed_json.get("questions", [])


def generate_questions(jd: str):
    try:
        if not jd or not jd.strip():
            raise ValueError("Job description string is empty.")

        print("🔄 Step 1: Extracting skills...")
        extracted_info = extract(jd)

        # Guard rail: If skills list came back empty, let's inject a fallback so gen() has something to work with
        if not extracted_info.get("skills"):
            print("⚠️ Warning: No skills were extracted. Adding a general technical fallback.")
            extracted_info["skills"] = ["General Software Engineering"]

        print("🔄 Step 2: Generating questions...")
        questions = gen(extracted_info)
        questions.append("Are you an immediate joiner?")
        print(f"🔄 Questions are generated as below:\n{questions}")
        return questions

    except ValueError as ve:
        print(f"❌ Validation Error: {ve}", file=sys.stderr)
        raise

    except Exception as e:
        print(f"💥 Failed to generate questions: {e}", file=sys.stderr)
        raise
