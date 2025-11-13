# models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, func
from .database import Base

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)           # Event Name
    description = Column(Text, nullable=True)                        # Event Description
    discussion = Column(Text, nullable=True)                         # Event Discussion (comments/notes)
    image = Column(String(300), nullable=True)                       # Event Image (filename or URL)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=False), server_default=func.now())
    updated_at = Column(DateTime(timezone=False), server_default=func.now(), onupdate=func.now())
