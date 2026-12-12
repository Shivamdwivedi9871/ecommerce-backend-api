from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    role : str = Field(default='user')

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str
    
    class Config():
        from_attributes = True

class Token(BaseModel):
    access_token:str
    token_type: str = Field(default='bearer')

class ForgetPasswordReset(BaseModel):
    email:EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password : str = Field(min_length=6)