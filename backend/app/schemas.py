# schemas.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class EventBase(BaseModel):
    name: str
    description: Optional[str] = None
    discussion: Optional[str] = None
    is_active: Optional[bool] = True

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    discussion: Optional[str] = None
    is_active: Optional[bool] = None

class EventOut(EventBase):
    id: int
    image: Optional[str] = None            # URL or path to image
    created_at: Optional[datetime]
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
