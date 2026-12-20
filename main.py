from fastapi import FastAPI
from src.utils.db import Base, engine
from src.user.models import UserModel
from src.tasks.models import TaskModel
from src.user.router import user_routes
from src.tasks.router import task_routes

Base.metadata.create_all(engine)

app = FastAPI(title="Task Management App.")

app.include_router(user_routes)
app.include_router(task_routes)