from fastapi import APIRouter, Depends
from src.tasks import controller
from src.tasks.dtos import TaskSchema, TaskResponseSchema
from src.utils.db import get_db
from src.utils.helpers import is_authenticated

task_routes = APIRouter(prefix="/tasks")

@task_routes.post("/create", response_model=TaskResponseSchema)
def create_task(body:TaskSchema, db=Depends(get_db), user=Depends(is_authenticated)):
    return controller.create_task(body, db, user)

@task_routes.put("/update/{task_id}")
def update_task(body:TaskSchema, db=Depends(get_db)):
    return controller.update_task(body, db)