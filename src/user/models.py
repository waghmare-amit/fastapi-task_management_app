from sqlalchemy import Column, Integer, String
from src.utils.db import Base

class UserModel(Base):
    __tablename__ = "user_table"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    name = Column(String(100))
    age = Column(Integer)
    email = Column(String(255), unique=True, nullable=False, index=True)