from fastapi import APIRouter, Depends, Query, status
from src.tasks import controller
from src.tasks.dtos import TaskSchema, TaskResponseSchema, TaskUpdateSchema
from src.utils.db import get_db
from src.utils.helpers import is_authenticated
from typing import List

task_routes = APIRouter(prefix="/tasks")

@task_routes.post("/create", response_model=TaskResponseSchema, status_code=status.HTTP_201_CREATED)
def create_task(body:TaskSchema, db=Depends(get_db), user=Depends(is_authenticated)):
    return controller.create_task(body, db, user)

@task_routes.get("/get_all")
def get_all_tasks(skip:int=Query(0,ge=0), limit:int=Query(10,ge=1,le=100), is_completed:bool|None=None, search:str|None=Query(None,max_length=100),db=Depends(get_db), user=Depends(is_authenticated)):
    return controller.get_all_tasks(skip, limit, is_completed, search, db, user)

@task_routes.get("/get_one/{task_id}")
def get_one_task(task_id:int, db=Depends(get_db), user=Depends(is_authenticated)):
    return controller.get_one_task(task_id, db, user)

@task_routes.patch("/update/{task_id}", response_model=TaskResponseSchema)
def update_task(body:TaskUpdateSchema, task_id:int, db=Depends(get_db), user=Depends(is_authenticated)):
    return controller.update_task(body, task_id, db, user)

@task_routes.delete("/delete/{task_id}")
def delete_task(task_id:int, db=Depends(get_db), user=Depends(is_authenticated)):
    return controller.delete_task(task_id, db, user)