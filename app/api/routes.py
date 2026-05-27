from fastapi import APIRouter, UploadFile, File, Form
from app.utils.file_loader import load_document
from app.services.jd_parser import generate_questions
from app.services.intent import detect_intent
from app.services.rag import policy_qa
from app.memory.state import ConversationState

router = APIRouter()
state = ConversationState()


@router.post("/init")
async def init_chat(file: UploadFile = File(...)):
    content = await file.read()
    jd_text = load_document(content, file.filename)

    questions = generate_questions(jd_text)
    state.initialize(questions)
    print(questions)

    return {"question": questions[0]}


@router.post("/chat")
async def chat(message: str = Form(...)):
    intent = detect_intent(message)

    if intent == "policy":
        print(f"🔍 Question detected. Running local RAG for: '{message}'")

        policy_answer = policy_qa(message)

        current_q = state.get_current_question()
        return {
            "response": f"{policy_answer}\n\nMoving back to the interview: {current_q}"
        }

    current_q = state.get_current_question()
    state.save_answer(message)

    if current_q and "immediate joiner" in current_q.lower():
        if message.strip().lower() in ["yes", "y", "yeah", "true"]:
            state.inject_next_question("What is your expected joining date? (DD/MM/YYYY)")
            return {"response": "What is your expected joining date? (DD/MM/YYYY)"}

    next_q = state.next_question()
    return {"response": next_q or "Interview completed. Thank you!"}
