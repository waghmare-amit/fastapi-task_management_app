from src.utils.db import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from datetime import datetime, timezone

class TaskModel(Base):
    __tablename__ = "task_table"

    created_at = Column(DateTime, default=lambda:datetime.now(timezone.utc), nullable=False)
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    description = Column(String(500))
    is_completed = Column(Boolean, default=False, nullable=False)
    user_id = Column(Integer, ForeignKey("user_table.id"), nullable=False, index=True)