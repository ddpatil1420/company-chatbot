from sqlalchemy.orm import Session
from app.db import models


def create_session(db: Session):
    session = models.Session()
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def save_jd(db: Session, session_id: int, content: str):
    jd = models.JobDescription(session_id=session_id, content=content)
    db.add(jd)
    db.commit()


def save_questions(db: Session, session_id: int, generated_json_list: list):
    for item in generated_json_list:
        if isinstance(item, dict):
            question_text = item.get("question", "")
            expected_answer = item.get("expected", None)
        elif isinstance(item, str):
            question_text = item
            expected_answer = None
        else:
            continue

        if not question_text:
            continue

        db_q = models.Question(
            session_id=session_id,
            question_text=question_text,
            expected_answer=expected_answer
        )
        db.add(db_q)

    db.commit()


def get_questions(db: Session, session_id: int):
    return db.query(models.Question).filter_by(session_id=session_id).all()


def save_answer(db: Session, session_id: int, question_id: int, answer: str):
    db.add(models.Answer(
        session_id=session_id,
        question_id=question_id,
        answer_text=answer
    ))
    db.commit()


def save_chat(db: Session, session_id: int, role: str, message: str):
    db.add(models.ChatHistory(
        session_id=session_id,
        role=role,
        message=message
    ))
    db.commit()


def get_chat_history(db: Session, session_id: int):
    return db.query(models.ChatHistory) \
        .filter_by(session_id=session_id) \
        .order_by(models.ChatHistory.created_at) \
        .all()


def get_session(db: Session, session_id: int):
    return db.query(models.Session).filter_by(id=session_id).first()


def update_index(db: Session, session_id: int):
    session = get_session(db, session_id)
    session.current_index += 1
    db.commit()
