from celery import Celery
import time
from app.core.logger import logger
from app.core.config import settings

celery_app = Celery('ecommerce worker', broker=settings.BROKER_URL, backend=settings.BROKER_URL)

@celery_app.task
def send_order_email(email:str, order_id:int, total:float):
    time.sleep(2)
    logger.info(f"Order Confirmation Email sent to {email} for order # {order_id} (Total: {total})")
    return f'Sent to {email}'