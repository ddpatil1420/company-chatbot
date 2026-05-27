import sys
import os
import json
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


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
    system_prompt = ("You are a data extraction assistant. "
                     "You must analyze the provided Job Description and output ONLY a valid JSON object with keys 'skills' (array of strings) and 'location' (string or null). Do not include any other text.")
    user_prompt = f"Job Description:\n{jd}"

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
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

    system_prompt = (
        "You are an HR screening assistant. Your task is to generate a list of 4-6 quick qualification questions "
        "based on the provided skills and location.\n\n"

        "STRICT QUESTION CRITERIA:\n"
        "1. Every question MUST be answerable ONLY by a number or a simple 'Yes'/'No'.\n"
        "2. Do NOT ask open-ended questions.\n\n"

        "STRICT PRIORITY ORDERING:\n"
        "You must order the questions exactly by these priorities:\n"
        "- Priority 1 (First): Technical skills. Ask 'How many years of experience...' or 'Do you have experience with...' for the main skills listed.\n"
        "- Priority 2 (Last): Logistics and Location. Ask about relocation or availability at the very end of the list.\n\n"

        "Output ONLY a valid JSON object with a single key 'questions' containing a prioritized array of strings."
    )

    user_prompt = f"Primary Technical Skills: {skills}\nSecondary Location Constraint: {location}"

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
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

        return questions

    except ValueError as ve:
        print(f"❌ Validation Error: {ve}", file=sys.stderr)
        raise

    except Exception as e:
        print(f"💥 Failed to generate questions: {e}", file=sys.stderr)
        raise
