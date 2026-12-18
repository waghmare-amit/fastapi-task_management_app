from fastapi import FastAPI
from src.utils.db import Base, engine
from src.user.models import UserModel

Base.metadata.create_all(engine)

app = FastAPI(title="Task Management App.")