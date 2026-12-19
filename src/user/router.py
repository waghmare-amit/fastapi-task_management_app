from fastapi import APIRouter, Depends
from src.user import controller
from src.user.dtos import UserSchema
from src.utils.db import get_db

user_routes = APIRouter(prefix="/user")

@user_routes.post("/register")
def register_user(body:UserSchema, db=Depends(get_db)):
    return controller.register_user(body, db)