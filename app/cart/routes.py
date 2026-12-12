from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.auth.utils import get_current_user
from app.auth.models import User
from app.products.models import Product
from app.cart.models import CartItems
from app.cart.schemas import CartAdd, CartUpdate, CartItemResponse

router = APIRouter(prefix='/cart', tags=['Cart'])

@router.post('/add', response_model=CartItemResponse, status_code=201)
def create_cart(cart_data: CartAdd, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    product = db.query(Product).filter(Product.id==cart_data.product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail='Product Not Found')
    
    existing_item = (db.query(CartItems).filter(CartItems.user_id==user.id, CartItems.product_id==cart_data.product_id).first())

    new_qty = (existing_item.quantity + cart_data.quantity if existing_item else cart_data.quantity)

    if new_qty > product.stock:
        raise HTTPException(status_code=400, detail='Not enough stock')

    if existing_item:
        existing_item.quantity = new_qty

        db.commit()
        db.refresh(existing_item)
        return existing_item
    new_item = CartItems(user_id=user.id, product_id=cart_data.product_id, quantity=cart_data.quantity)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item

@router.get('/',response_model=List[CartItemResponse])
async def cart_detail(user:User=Depends(get_current_user), db:Session=Depends(get_db)):
    cart_items = db.query(CartItems).filter(CartItems.user_id==user.id).all()

    return cart_items

@router.put('/{product_id}', response_model=CartItemResponse)
def update_cart(product_id:int, data:CartUpdate, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    items = db.query(CartItems).filter(CartItems.product_id==product_id, CartItems.user_id==user.id).first()

    if not items:
        raise HTTPException(status_code=404, detail='Item not found')
    
    if data.quantity > items.product.stock:
        raise HTTPException(status_code=400, detail='Not enough stock')
    items.quantity = data.quantity
    db.commit()
    db.refresh(items)
    return items

@router.delete('/{product_id}', status_code=202)
def delete_item(product_id:int, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    item = db.query(CartItems).filter(CartItems.user_id==user.id, CartItems.product_id==product_id).first()
    if not item:
        raise HTTPException(status_code=404, detail='Item not found')
    
    db.delete(item)
    db.commit()
    return {
        'message': 'Item deleted successfully'
    }
