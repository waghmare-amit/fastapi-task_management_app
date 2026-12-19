from fastapi import HTTPException, Request, status, Depends
from sqlalchemy.orm import Session
import jwt
from src.utils.settings import settings
from src.user.models import UserModel
from src.utils.db import get_db

def is_authenticated(request:Request, db=Depends(get_db)):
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