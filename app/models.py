"""6개 필드만 가진 단일 노트 모델."""
from datetime import datetime,timezone
from sqlalchemy import String,Text
from sqlalchemy.orm import Mapped,mapped_column
from .database import Base
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
class Note(Base):
    __tablename__='notes'
    id:Mapped[int]=mapped_column(primary_key=True)
    title:Mapped[str]=mapped_column(String(100))
    content:Mapped[str]=mapped_column(Text)
    status:Mapped[str]=mapped_column(String(20),default='learning')
    created_at:Mapped[str]=mapped_column(default=now)
    updated_at:Mapped[str]=mapped_column(default=now,onupdate=now)
