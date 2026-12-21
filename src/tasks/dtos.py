from pydantic import BaseModel, Field
from datetime import datetime

class TaskSchema(BaseModel):
    title : str = Field(min_length=1, max_length=100)
    description : str | None = Field(default=None, max_length=500)
    is_completed : bool = False
    
class TaskResponseSchema(BaseModel):
    id : int
    title : str
    description : str | None
    is_completed : bool
    user_id : int
    created_at : datetime

class TaskUpdateSchema(BaseModel):
    title : str | None = Field(default=None, min_length=1, max_length=100)
    description : str | None = Field(default=None, max_length=500)
    is_completed : bool | None = None