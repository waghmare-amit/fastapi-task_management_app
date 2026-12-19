from fastapi import APIRouter
from src.user import controller

user_routes = APIRouter(prefix="/user")

@user_routes.post("/register")
def register_user():
    return controller.register_user()