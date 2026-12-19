from fastapi import APIRouter
from src.user import controller
from src.user.dtos import UserSchema

user_routes = APIRouter(prefix="/user")

@user_routes.post("/register")
def register_user(body:UserSchema):
    return controller.register_user(body)