"""노트 DB 접근을 라우터와 분리."""
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Note
def list_notes(db:Session,q:str=''):
    statement=select(Note).order_by(Note.id.desc())
    if q:statement=statement.where(Note.title.contains(q,autoescape=True))
    return list(db.scalars(statement))
def get_note(db:Session,id:int):return db.get(Note,id)
def save(db:Session,note:Note):db.add(note);db.commit();db.refresh(note);return note
def delete(db:Session,note:Note):db.delete(note);db.commit()
