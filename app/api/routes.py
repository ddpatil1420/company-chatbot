from fastapi import APIRouter, Form, Depends, HTTPException
from groq import Groq

from app.core.config import GROQ_API_KEY
from app.services.jd_parser import generate_questions
from app.services.intent import detect_intent
from app.services.rag import policy_qa
from app.db.database import get_db
from app.db import crud
from sqlalchemy.orm import Session
from app.services.pinecone_clinet import index
from app.services.validate_answer import validate_answer_with_groq

router = APIRouter()
client = Groq(api_key=GROQ_API_KEY)


@router.post("/init")
async def init_chat(jd_id: str, db: Session = Depends(get_db)):
    try:
        print(f"🔄 Initializing the chat conversation for JD: '{jd_id}'")
        fetch_response = index.fetch(ids=[jd_id])
        if not fetch_response or jd_id not in fetch_response['vectors']:
            raise HTTPException(status_code=404, detail="Job Description not found.")

        jd_text = fetch_response['vectors'][jd_id]['metadata']['text']
        print(f"🔄 Got the JD in text")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Vector store error: {str(e)}")

    session = crud.create_session(db)
    crud.save_jd(db, session.id, jd_text)

    try:
        questions = generate_questions(jd_text, client)
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=f"Data processing error: {str(ve)}")
    except Exception:
        raise HTTPException(status_code=500, detail="LLM failed to generate valid structured questions.")

    crud.save_questions(db, session.id, questions)
    print(f"🔄 Questions generated: {questions}")

    return {
        "session_id": session.id,
        "question": questions[0],
        "all_questions": questions
    }


@router.post("/chat")
async def chat(session_id: int = Form(...), message: str = Form(...), db: Session = Depends(get_db)):
    print(f"🔄 Received message {message} from the user: {session_id}")
    session = crud.get_session(db, session_id)
    questions = crud.get_questions(db, session_id)

    if session.current_index >= len(questions):
        return {
            "response": "This interview session has concluded. No further responses can be accepted.",
            "is_policy": False
        }

    intent = detect_intent(message, client)
    print(f"🔄 User intent is: {intent}")

    if intent == "policy":
        print(f"🔍 Question detected. Running local RAG for: '{message}'")
        policy_answer = policy_qa(message, client)

        crud.save_chat(db, session_id, "user", message)
        crud.save_chat(db, session_id, "bot", policy_answer)

        current_q = None
        if session.current_index < len(questions):
            current_q = questions[session.current_index].question_text

        return {
            "response": [
                policy_answer,
                current_q
            ],
            "is_policy": True
        }

    current_q_obj = questions[session.current_index]
    current_q = current_q_obj.question_text

    crud.save_chat(db, session_id, "user", message)
    crud.save_answer(db, session_id, current_q_obj.id, message)

    if hasattr(current_q_obj, "expected_answer") and current_q_obj.expected_answer:
        print(f"🔄 User answer is : {message} and expected answer is: {current_q_obj.expected_answer}")
        is_qualified = validate_answer_with_groq(
            client=client,
            question=current_q,
            expected=current_q_obj.expected_answer,
            user_answer=message
        )

        print(f"🔄 Is user qualified: {is_qualified}")
        if not is_qualified:
            session.current_index = len(questions)
            db.commit()

            termination_msg = (
                f"Thank you for your response. However, our requirements specify we are looking "
                f"for a candidate who meets the criteria: '{current_q_obj.expected_answer}'. "
                f"Therefore, we cannot proceed further with your application at this stage. Thank you!"
            )
            crud.save_chat(db, session_id, "bot", termination_msg)

            return {
                "response": termination_msg,
                "is_policy": False
            }

    crud.update_index(db, session_id)

    if "immediate joiner" in current_q.lower():
        print(f"🔄 Is user immediate joiner: {message}")
        if message.strip().lower() in ["yes", "y", "yeah", "true"]:
            new_q = "What is your expected joining date? (DD/MM/YYYY)"
            crud.save_questions(db, session_id, [new_q])

            crud.save_chat(db, session_id, "bot", new_q)

            return {
                "response": new_q,
                "is_policy": False
            }

    session = crud.get_session(db, session_id)
    questions = crud.get_questions(db, session_id)

    if session.current_index < len(questions):
        next_q = questions[session.current_index].question_text
        crud.save_chat(db, session_id, "bot", next_q)

        return {
            "response": next_q,
            "is_policy": False
        }

    completion_msg = "Thank you for your response! Bye!!!"
    crud.save_chat(db, session_id, "bot", completion_msg)

    return {
        "response": completion_msg,
        "is_policy": False
    }
