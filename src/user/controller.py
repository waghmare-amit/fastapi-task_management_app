from fastapi import HTTPException, status, Request
from sqlalchemy.orm import Session
from src.user.dtos import UserSchema, LoginSchema
from src.user.models import UserModel
from pwdlib import PasswordHash
import jwt
from src.utils.settings import settings
from datetime import datetime, timedelta


password_hash = PasswordHash.recommended()
def get_password_hash(password):
    return password_hash.hash(password)
def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def register_user(body:UserSchema, db:Session):
    data = body.model_dump()

    is_user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if is_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="username already exists")
    is_user = db.query(UserModel).filter(UserModel.email == body.email).first()
    if is_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="email already exists")
    
    hashed_password = get_password_hash(body.password)

    new_user = UserModel(
        username = data["username"],
        hashed_password = hashed_password,
        name = data["name"],
        age = data["age"],
        email = data["email"]
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def login_user(body:LoginSchema, db:Session):
    user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong username")
    if not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong password")

    exp_time = datetime.now() + timedelta(seconds=settings.EXP_TIME)
    token = jwt.encode({"_id":user.id, "exp":exp_time}, settings.SECRET_KEY, settings.ALGORITHM)

    return {"token": token}

def is_authenticated(request:Request, db:Session):
    token = request.headers.get("authorization")
    if not token:
        return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

    just_token = token.split(" ")[-1]
    data = jwt.decode(just_token, settings.SECRET_KEY, settings.ALGORITHM)

    user_id = data.get("_id")
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")
    
    return user
