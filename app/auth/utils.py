import bcrypt
from jose import jwt, JWTError
from datetime import datetime, timezone, timedelta
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.auth.models import User 

security = HTTPBearer()

def hashed_password(password):
    hashed = password.encode('utf-8')
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(hashed, salt).decode('utf-8')

def verify_password(password, hashed_password):
    if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
        return True
    return False

def create_access_token(data:dict):
    to_include = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_TIME)
    to_include.update({'exp': expire})
    token = jwt.encode(to_include, settings.SECRET_KEY, settings.ALGORITHM)

    return token

def get_current_user(credential = Depends(security) , db:Session = Depends(get_db)):
    token = credential.credentials
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

        email = payload.get('sub')
            
    except JWTError:
        raise HTTPException(status_code=401, detail= 'Anuthorized')
    
    if not email or not token:
            raise HTTPException(status_code=401, detail= 'Anuthorized')
    
    user = db.query(User).filter(User.email==email).first() 

    if not user:
        raise HTTPException(status_code=401, detail='User not found')

    return user

def require_admin(current_user:User=Depends(get_current_user)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail='Forbidden')
    
    return current_user

def create_reset_token(email):
    token = create_access_token(data={'sub': email, 'type':'reset', 'expiry':15})
    return token

def decode_reset_token(token):
    try:
        return (jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]))
    except JWTError:
        raise HTTPException(status_code=401, detail='Invalid Token')