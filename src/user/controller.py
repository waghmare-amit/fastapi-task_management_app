from sqlalchemy.orm import Session
from src.user.dtos import UserSchema

def register_user(body:UserSchema, db:Session):
    return body