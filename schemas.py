from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=50000)


class NoteOut(NoteIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=10000)


class QAOut(Question):
    model_config = ConfigDict(from_attributes=True)
    id: int
    answer: str
    created_at: datetime
