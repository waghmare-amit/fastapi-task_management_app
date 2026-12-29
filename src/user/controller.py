from fastapi import HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from src.user.dtos import UserSchema, LoginSchema, RefreshSchema
from src.user.models import UserModel
from src.utils.helpers import create_token
from src.utils.mail import send_welcome_email
from pwdlib import PasswordHash
from src.utils.settings import settings
from datetime import timedelta
import jwt
from jwt.exceptions import InvalidTokenError


password_hash = PasswordHash.recommended()
def get_password_hash(password):
    return password_hash.hash(password)
def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

async def register_user(body:UserSchema, bg_task:BackgroundTasks, db:Session):
    is_user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if is_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    is_user = db.query(UserModel).filter(UserModel.email == body.email).first()
    if is_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")
    
    hashed_password = get_password_hash(body.password)

    new_user = UserModel(
        username = body.username,
        hashed_password = hashed_password,
        name = body.name,
        age = body.age,
        email = body.email
    )
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")
    db.refresh(new_user)

    bg_task.add_task(send_welcome_email, [new_user.email])

    return new_user

def login_user(body:LoginSchema, db:Session):
    user = db.query(UserModel).filter(UserModel.username == body.username).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    access_token = create_token(user_id=user.id, token_type="access", lifetime=timedelta(minutes=settings.EXP_TIME))
    refresh_token = create_token(user_id=user.id, token_type="refresh", lifetime=timedelta(days=settings.REFRESH_EXP_TIME))

    return {"access_token": access_token,"refresh_token": refresh_token, "token_type": "bearer"}

def refresh_access_token(body:RefreshSchema, db:Session):
    unauthorized = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

    try:
        data = jwt.decode(body.refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except InvalidTokenError:
        raise unauthorized

    if data.get("type") != "refresh":
        raise unauthorized

    user_id = data.get("_id")
    if user_id is None:
        raise unauthorized

    user = db.get(UserModel, user_id)
    if not user:
        raise unauthorized

    new_access_token = create_token(user_id, "access", timedelta(minutes=settings.EXP_TIME))

    return {"access_token": new_access_token, "token_type": "bearer"}