from fastapi import APIRouter, Depends, Request
from src.user import controller
from src.user.dtos import UserSchema, UserResponseSchema, LoginSchema
from src.utils.db import get_db

user_routes = APIRouter(prefix="/user")

@user_routes.post("/register", response_model=UserResponseSchema)
def register_user(body:UserSchema, db=Depends(get_db)):
    return controller.register_user(body, db)

@user_routes.post("/login")
def login_user(body:LoginSchema, db=Depends(get_db)):
    return controller.login_user(body, db)

@user_routes.get("/is_auth")
def is_authenticated(request:Request, db=Depends(get_db)):
    return controller.is_authenticated(request, db)