from fastapi import APIRouter, Form, Depends, HTTPException
from app.services.jd_parser import generate_questions
from app.services.intent import detect_intent
from app.services.rag import policy_qa
from app.db.database import get_db
from app.db import crud
from sqlalchemy.orm import Session
from app.services.pinecone_clinet import index

router = APIRouter()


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
        questions = generate_questions(jd_text)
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
    intent = detect_intent(message)

    if intent == "policy":
        print(f"🔍 Question detected. Running local RAG for: '{message}'")
        policy_answer = policy_qa(message)

        crud.save_chat(db, session_id, "user", message)
        crud.save_chat(db, session_id, "bot", policy_answer)

        session = crud.get_session(db, session_id)
        questions = crud.get_questions(db, session_id)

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

    session = crud.get_session(db, session_id)
    questions = crud.get_questions(db, session_id)

    if session.current_index >= len(questions):
        return {
            "response": "Interview completed. Thank you!",
            "is_policy": False
        }

    current_q_obj = questions[session.current_index]
    current_q = current_q_obj.question_text

    crud.save_answer(db, session_id, current_q_obj.id, message)
    crud.update_index(db, session_id)

    crud.save_chat(db, session_id, "user", message)

    if "immediate joiner" in current_q.lower():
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

    return {
        "response": "Thank you for your response! Bye!!!",
        "is_policy": False
    }
