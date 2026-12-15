from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session
from app.auth import schemas
from app.core.database import get_db
from app.auth.models import User
from app.auth import utils
from app.core.limiter import limiter

router = APIRouter(prefix="/auth", tags=['Auth'])

@router.post('/signup', response_model=schemas.UserResponse, status_code=201)
def create_user(user_data:schemas.UserCreate, db:Session = Depends(get_db)):
    if db.query(User).filter(User.email==user_data.email).first():
        raise HTTPException(status_code=400, detail='User Already Exist')
    
    hashed_password = utils.hashed_password(user_data.password)
    new_user = User(email=user_data.email, hashed_password=hashed_password, role=user_data.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post('/login', response_model=schemas.Token)
@limiter.limit("30/minute")
def user_login(request:Request, login_data: schemas.UserLogin, db:Session = Depends(get_db)):
    user =  db.query(User).filter(User.email == login_data.email).first()

    if not user:
        raise HTTPException(status_code=401, detail='User Not found')
    if not utils.verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail='Invalid Credentials')
    
    access_token = utils.create_access_token({'sub': user.email})
    
    return {
        'access_token': access_token,
        'token_type': 'bearer'
    }

@router.get("/me", response_model=schemas.UserResponse)
def get_current_user(current_user: User = Depends(utils.get_current_user)):
    return current_user

@router.post('/forgot-password', status_code=200)
def forgot_password(input:schemas.ForgetPasswordReset, db:Session=Depends(get_db)):
    user = db.query(User).filter(User.email==input.email).first()

    if not user:
        raise HTTPException(status_code=404, detail='User not found')
    token = utils.create_reset_token(user.email)
    return {'reset_token': token}

@router.post('/reset-password', status_code=201)
def reset_password(input:schemas.ResetPasswordRequest, db:Session=Depends(get_db)):
    payload = utils.decode_reset_token(input.token)

    if payload.get('type') != 'reset':
        raise HTTPException(status_code=401, detail='Invalid Token')
    email = payload.get('sub')
    user = db.query(User).filter(User.email==email).first()
    if not user:
        raise HTTPException(status_code=404, detail='User Not found')
    
    user.hashed_password= utils.hashed_password(input.new_password)
    db.commit()
    return {'message': 'Password reset successfull'}