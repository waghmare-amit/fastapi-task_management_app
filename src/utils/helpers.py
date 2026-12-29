from fastapi import HTTPException, Request, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
import jwt
from jwt.exceptions import InvalidTokenError
from src.utils.settings import settings
from src.user.models import UserModel
from src.utils.db import get_db
from datetime import datetime, timedelta, timezone

bearer_scheme = HTTPBearer()

def is_authenticated(credentials:HTTPAuthorizationCredentials=Depends(bearer_scheme), db=Depends(get_db)):
    try:
        token = credentials.credentials
        if not token:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

        data = jwt.decode(token, settings.SECRET_KEY, settings.ALGORITHM)

        if data.get("type") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")

        user_id = data.get("_id")
        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")
        
        return user
    
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="You are unauthorized")


def create_token(user_id:int, token_type:str, lifetime:timedelta):
    expiry = datetime.now(timezone.utc) + lifetime

    token = jwt.encode({"_id":user_id, "type": token_type, "exp": expiry}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return token
