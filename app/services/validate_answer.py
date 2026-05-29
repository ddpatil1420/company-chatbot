from app.core.prompts import SYSTEM_PROMPT_FOR_VALIDATION


def validate_answer_with_groq(client, question: str, expected: str, user_answer: str) -> bool:
    user_payload = (
        f"Question: {question}\n"
        f"Required: {expected}\n"
        f"Answer: {user_answer}\n"
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT_FOR_VALIDATION},
                {"role": "user", "content": user_payload}
            ],
            temperature=0.0,
        )
        result_text = completion.choices[0].message.content.strip().upper()
        return "TRUE" in result_text
    except Exception as e:
        print(f"❌ Error during Groq text validation execution: {str(e)}")
        # Fallback to True so an unexpected error doesn't accidentally boot a user out
        return True
