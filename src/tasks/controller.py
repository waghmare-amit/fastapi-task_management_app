from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.tasks.dtos import TaskSchema, TaskUpdateSchema
from src.user.models import UserModel
from src.tasks.models import TaskModel

def create_task(body:TaskSchema, db:Session, user:UserModel):
    new_task = TaskModel(
        title = body.title,
        description = body.description,
        is_completed = body.is_completed,
        user_id = user.id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task

def get_all_tasks(skip:int, limit:int, is_completed:bool|None, search:str|None,db:Session, user:UserModel):
    query = db.query(TaskModel).filter(TaskModel.user_id == user.id)
    if is_completed is not None:
        query = query.filter(TaskModel.is_completed == is_completed)
    if search:
        query = query.filter(TaskModel.title.ilike(f"%{search}%"))
    all_tasks = query.order_by(TaskModel.created_at.desc()).offset(skip).limit(limit).all()

    return all_tasks

def get_one_task(task_id:int, db:Session, user:UserModel):
    one_task = db.get(TaskModel, task_id)

    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task ID not found")
    if one_task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task ID not found")

    return one_task

def update_task(body:TaskUpdateSchema, task_id:int, db:Session, user:UserModel):
    one_task = db.get(TaskModel, task_id)
    if not one_task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if one_task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    

    body_data = body.model_dump(exclude_unset=True, exclude_none=True)

    for field, value in body_data.items():
        setattr(one_task, field, value)
    db.commit()
    db.refresh(one_task)

    return one_task

def delete_task(task_id:int, db:Session, user:UserModel):
    one_task = db.get(TaskModel, task_id)

    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if one_task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    db.delete(one_task)
    db.commit()

    return None
    