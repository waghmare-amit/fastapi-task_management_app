from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey

class TaskModel(BaseModel):
    __tablename__ = "user_task"

    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    description = Column(String(500))
    is_completed = Column(Boolean, default=False, nullable=False)
    user_id = Column(Integer, ForeignKey("user_table.id"), nullable=False, index=True)