from pydantic import BaseModel


class ChatMessage(BaseModel):
    session_id: int
    message: str


class AnswerCreate(BaseModel):
    session_id: int
    question_id: int
    answer_text: str
