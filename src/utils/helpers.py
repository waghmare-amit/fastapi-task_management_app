from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt
from jwt.exceptions import InvalidTokenError
from src.utils.settings import settings
from src.user.models import UserModel
from src.utils.db import get_db
from datetime import datetime, timedelta, timezone

bearer_scheme = HTTPBearer()

def is_authenticated(credentials:HTTPAuthorizationCredentials=Depends(bearer_scheme), db:Session=Depends(get_db)):
    unauthorized = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

    token = credentials.credentials
    try:
        data = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except InvalidTokenError:
            raise unauthorized

    if data.get("type") != "access":
        raise unauthorized

    user_id = data.get("_id")
    if user_id is None:
        raise unauthorized
    
    user = db.get(UserModel, user_id)
    if not user:
        raise unauthorized
    
    return user


def create_token(user_id:int, token_type:str, lifetime:timedelta):
    expiry = datetime.now(timezone.utc) + lifetime

    token = jwt.encode({"_id":user_id, "type": token_type, "exp": expiry}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return token
