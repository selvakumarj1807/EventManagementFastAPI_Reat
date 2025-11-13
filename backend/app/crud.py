# crud.py
from sqlalchemy.orm import Session
from . import models, schemas

def create_event(db: Session, event_in: schemas.EventCreate, image_path: str | None = None) -> models.Event:
    db_event = models.Event(
        name=event_in.name,
        description=event_in.description,
        discussion=event_in.discussion,
        image=image_path,
        is_active=event_in.is_active
    )
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def get_event(db: Session, event_id: int):
    return db.query(models.Event).filter(models.Event.id == event_id).first()

def get_events(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Event).offset(skip).limit(limit).all()

def update_event(db: Session, event: models.Event, event_in: schemas.EventUpdate, image_path: str | None = None):
    if event_in.name is not None:
        event.name = event_in.name
    if event_in.description is not None:
        event.description = event_in.description
    if event_in.discussion is not None:
        event.discussion = event_in.discussion
    if event_in.is_active is not None:
        event.is_active = event_in.is_active
    if image_path is not None:
        event.image = image_path
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

def delete_event(db: Session, event: models.Event):
    db.delete(event)
    db.commit()
