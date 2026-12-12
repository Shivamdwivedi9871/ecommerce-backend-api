from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, Annotated
from app.core.database import get_db
from app.auth.utils import require_admin
from app.products.models import Product
from app.products.schemas import ProductCreate, ProductResponse, ProductUpdate, PaginatedResponse
from app.core.cache import redis_client, clear_product_cache
import json

admin_router = APIRouter(prefix='/admin/products', tags=['Admin Products'])
public_router = APIRouter(prefix='/products', tags=['Products'])


'''--ADMIN Routes'''
@admin_router.post('/create-product', response_model=ProductResponse, status_code=201)
def create_product(product_data:ProductCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):

    new_products = Product(**product_data.model_dump())
    db.add(new_products)
    db.commit()
    db.refresh(new_products)

    clear_product_cache()

    return new_products

@admin_router.put('/{product_id}', response_model=ProductResponse)
def update_product(product_id:int, update_product:ProductUpdate,db: Session=Depends(get_db), admin=Depends(require_admin)):
    product = db.query(Product).filter(Product.id==product_id).first()

    if not product:
        raise HTTPException(status_code=404, detail='Product Not Found')
    
    for key, value in update_product.model_dump(exclude_unset=True).items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    clear_product_cache()
    return product


@admin_router.delete('/{product_id}')
def delete_product(product_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    product = db.query(Product).filter(Product.id == product_id).first()

    if product is None:
        raise HTTPException (status_code=404, detail='Product not found')
    db.delete(product)
    db.commit()
    clear_product_cache()
    return {'message': 'Product deleted successfully'}

'''---Public Route---'''

@public_router.get('/', response_model=PaginatedResponse)
def product_details(search:Optional[str] = Query(default=None), category:Optional[str] = Query(default=None), page: int = Query(default=1, ge=1), page_size:int = Query(default=10, ge=1, le=50), db:Session=Depends(get_db)):

    key = f'products:{search}:{category}:{page}:{page_size}'
    try:
        cached = redis_client.get(key)
        if cached:
            return json.loads(cached)
    except Exception:
        pass

    query = db.query(Product)

    if search:
        query=query.filter(Product.name.ilike(f'%{search}%'))
    if category:
        query=query.filter(Product.category==category)
    total = query.count()
    skip = (page-1) * page_size
    items = query.offset(skip).limit(page_size).all()

    items_list = [ProductResponse.model_validate(i).model_dump() for i in items]

    result =  {'total': total, 'page':page, 'page_size': page_size, 'items': items_list}
    try:
        redis_client.setex(key, 60, json.dumps(result))
    except Exception:
        pass

    return result


