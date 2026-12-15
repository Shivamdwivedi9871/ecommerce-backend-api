from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.auth.utils import require_admin, get_current_user
from app.ai.rag import sync_products, ask_question
from app.ai.agent import run_agent
from app.auth.models import User

router = APIRouter(prefix='/ai', tags=['AI Assistant'])

class AskQuestion(BaseModel):
    question:str

@router.post('/sync')
def sync(admin=Depends(require_admin), db:Session=Depends(get_db)):
    count = sync_products(db)
    return {'message': f'Synced {count} Products'}

@router.post('/ask')
def ask_ques(data:AskQuestion):
    answer = ask_question(data.question)
    return {'answer': answer}

@router.post('/agent')
def agent(data:AskQuestion, user:User=Depends(get_current_user), db:Session=Depends(get_db)):
    answer = run_agent(data.question, user.id, db)
    return {'answer':answer}