from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CardCreate(BaseModel):
    front: str
    back: str


class CardUpdate(BaseModel):
    front: Optional[str] = None
    back: Optional[str] = None


class CardOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    front: str
    back: str
    deck_id: int
    created_at: datetime


class StudyAnswer(BaseModel):
    card_id: int
    known: bool


class StudyProgressOut(BaseModel):
    model_config = {"from_attributes": True}

    card_id: int
    known: bool
    last_reviewed: datetime
