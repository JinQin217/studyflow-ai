from pydantic import BaseModel

class Question(BaseModel):

    question: str
    options: list[str]
    correct_answer: int
    explanation: str

class Quiz(BaseModel):

    questions: list[Question]