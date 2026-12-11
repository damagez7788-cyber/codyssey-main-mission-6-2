"""입력과 상태 업무 규칙."""
from fastapi import HTTPException
from ..models import Note
from ..repositories import notes
STATES={'learning':'학습 중','practicing':'실습 중','done':'정리 완료'}
def validate(title:str,content:str,status:str):
    if not title.strip() or len(title)>100:raise ValueError('제목은 1~100자로 입력해주세요.')
    if not content.strip() or len(content)>5000:raise ValueError('내용은 1~5,000자로 입력해주세요.')
    if status not in STATES:raise ValueError('목록에서 상태를 선택해주세요.')
def require(db,id):
    note=notes.get_note(db,id)
    if note is None:raise HTTPException(404,'노트를 찾을 수 없습니다. 목록에서 다시 선택해주세요.')
    return note
def create(db,title,content,status):
    validate(title,content,status);return notes.save(db,Note(title=title.strip(),content=content.strip(),status=status))
def update(db,id,title,content,status):
    note=require(db,id);validate(title,content,status);note.title=title.strip();note.content=content.strip();note.status=status
    return notes.save(db,note)
