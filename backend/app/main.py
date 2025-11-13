# main.py
import os
from uuid import uuid4
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from . import models, schemas, crud
from .database import SessionLocal, engine

# load .env if present
load_dotenv()

# create DB tables (development convenience)
models.Base.metadata.create_all(bind=engine)

# app init
app = FastAPI(title="Events API")

# Uploads directory (ensure exists)
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Serve uploaded static files at /uploads
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# CORS
FRONTEND_ORIGINS = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000"
)
# FRONTEND_ORIGINS env can be a comma-separated list
allow_origins = [o.strip() for o in FRONTEND_ORIGINS.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Helpers
def _save_upload_file(file: UploadFile, upload_dir: str) -> str:
    """
    Save UploadFile to upload_dir with a uuid4 filename.
    Returns the relative path exposed to frontend (e.g. '/uploads/<filename>').
    """
    ext = os.path.splitext(file.filename)[1] or ".bin"
    unique_name = f"{uuid4().hex}{ext}"
    dest_path = os.path.join(upload_dir, unique_name)

    # read and write in chunks to avoid large memory usage
    with open(dest_path, "wb") as out_file:
        # UploadFile.file is a SpooledTemporaryFile with .read()
        content = file.file.read()
        out_file.write(content)
    # close underlying file
    try:
        file.file.close()
    except Exception:
        pass

    return f"/{upload_dir}/{unique_name}" if not f"/{upload_dir}/".startswith("/") else f"/{upload_dir}/{unique_name}"

# Endpoints

@app.post("/events/", response_model=schemas.EventOut, status_code=status.HTTP_201_CREATED)
async def create_event(
    name: str = Form(...),
    description: Optional[str] = Form(None),
    discussion: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """
    Create an event. Accepts multipart/form-data:
      - name: str (required)
      - description: str (optional)
      - discussion: str (optional)
      - image: file (optional)
    Returns the created Event (EventOut).
    """
    if not name or not name.strip():
        raise HTTPException(status_code=400, detail="`name` is required")

    image_path: Optional[str] = None
    if image:
        # basic content-type check (optional)
        content_type = (image.content_type or "").lower()
        if not content_type.startswith("image/"):
            # still allow but warn; you may choose to reject non-images
            raise HTTPException(status_code=400, detail="Uploaded file must be an image")
        image_path = _save_upload_file(image, UPLOAD_DIR)

    # create event schema and persist via crud (assumes crud.create_event accepts this signature)
    event_in = schemas.EventCreate(name=name.strip(), description=description, discussion=discussion)
    db_event = crud.create_event(db=db, event_in=event_in, image_path=image_path)
    return db_event

@app.get("/events/", response_model=List[schemas.EventOut])
def list_events(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    List events with pagination (skip, limit).
    """
    events = crud.get_events(db=db, skip=skip, limit=limit)
    return events

@app.get("/events/{event_id}", response_model=schemas.EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    db_event = crud.get_event(db=db, event_id=event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return db_event

@app.patch("/events/{event_id}", response_model=schemas.EventOut)
async def patch_event(
    event_id: int,
    name: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    discussion: Optional[str] = Form(None),
    is_active: Optional[bool] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """
    Partial update for an event. Accepts form values + optional image file.
    """
    db_event = crud.get_event(db=db, event_id=event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")

    image_path: Optional[str] = None
    if image:
        content_type = (image.content_type or "").lower()
        if not content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Uploaded file must be an image")
        image_path = _save_upload_file(image, UPLOAD_DIR)

    event_update = schemas.EventUpdate(
        name=name, description=description, discussion=discussion, is_active=is_active
    )
    updated = crud.update_event(db=db, event=db_event, event_in=event_update, image_path=image_path)
    return updated

@app.delete("/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    db_event = crud.get_event(db=db, event_id=event_id)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    crud.delete_event(db=db, event=db_event)
    return None
