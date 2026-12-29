from fastapi import APIRouter, Depends, status, BackgroundTasks
from src.user import controller
from src.user.dtos import UserSchema, UserResponseSchema, LoginSchema, RefreshSchema, TokenResponseSchema
from src.utils.db import get_db
from src.utils.helpers import is_authenticated
from src.utils import helpers

user_routes = APIRouter(prefix="/user")

@user_routes.post("/register", response_model=UserResponseSchema, status_code=status.HTTP_201_CREATED)
async def register_user(body:UserSchema, bg_task:BackgroundTasks, db=Depends(get_db)):
    return await controller.register_user(body, bg_task, db)

@user_routes.post("/login")
def login_user(body:LoginSchema, db=Depends(get_db)):
    return controller.login_user(body, db)

@user_routes.get("/is_auth", response_model=UserResponseSchema)
def is_authenticated(user=Depends(is_authenticated)):
    return user

@user_routes.post("/refresh", response_model=TokenResponseSchema)
def refresh_access_token(body:RefreshSchema, db=Depends(get_db)):
    return controller.refresh_access_token(body, db)
