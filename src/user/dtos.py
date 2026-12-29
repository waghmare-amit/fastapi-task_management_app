from pydantic import BaseModel, Field

class UserSchema(BaseModel):
    username : str = Field(min_length=3, max_length=50)
    password : str = Field(min_length=8, max_length=128)
    name : str | None = Field(default=None, max_length=120)
    age : int | None = Field(default=None, ge=0, le=120)
    email : str

class UserResponseSchema(BaseModel):
    id : int
    username : str
    name : str
    age : int 
    email : str

class LoginSchema(BaseModel):
    username : str
    password : str

class RefreshSchema(BaseModel):
    refresh_token : str

class TokenResponseSchema(BaseModel):
    access_token : str
    token_type : str