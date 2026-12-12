from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.core.database import get_db
from app.core.logger import logger
from app.auth.utils import get_current_user
from app.auth.models import User
from app.cart.models import CartItems
from app.orders.models import Order, OrderItem
from app.orders.schemas import OrderResponse
from app.core.workers import send_order_email

router = APIRouter(tags=['Orders'])

@router.post('/checkout', response_model=OrderResponse, status_code=201)
def create_order(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    cart_items = db.query(CartItems).filter(CartItems.user_id == user.id).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail='Cart not found')
    total = 0
    for item in cart_items:
        if item.quantity > item.product.stock:
            raise HTTPException(status_code=400, detail= f'Only {item.product.stock} left')
        total += item.quantity * item.product.price
    new_order = Order(user_id=user.id, total_amount=total, status='paid')
    db.add(new_order)
    db.flush()
    
    for item in cart_items:
        order_item = OrderItem(order_id=new_order.id, product_id= item.product_id, quantity=item.quantity, price_at_purchase=item.product.price)
        db.add(order_item)
        item.product.stock -= item.quantity
        db.delete(item)
    db.commit()
    db.refresh(new_order)
    logger.info(f'Order {new_order.id} placed by {user.id}')
    try:
        send_order_email.delay(user.email, new_order.id, total)
    except Exception:
        pass
    return new_order

@router.get('/orders', response_model=List[OrderResponse])
async def order_detail(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    orders= db.query(Order).options(joinedload(Order.items)).filter(Order.user_id==user.id).all()
    return orders