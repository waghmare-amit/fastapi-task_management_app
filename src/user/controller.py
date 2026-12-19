from sqlalchemy.orm import Session
from src.user.dtos import UserSchema
from src.user.models import UserModel
from pwdlib import PasswordHash


password_hash = PasswordHash.recommended()
def get_password_hash(password):
    return password_hash.hash(password)

def register_user(body:UserSchema, db:Session):
    data = body.model_dump()
    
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