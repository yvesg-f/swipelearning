from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DeckCreate(BaseModel):
    title: str
    description: Optional[str] = None


class DeckUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None


class DeckOut(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str
    description: Optional[str]
    user_id: int
    created_at: datetime
    updated_at: datetime
    card_count: int = 0
