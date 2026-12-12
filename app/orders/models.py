from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime
from sqlalchemy.orm import Session, relationship
from datetime import datetime, timezone
from app.core.database import Base

class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    total_amount = Column(Float, nullable=False)
    status = Column(String, default='pending')
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    items = relationship('OrderItem', back_populates='order')

class OrderItem(Base):
    __tablename__='order_items'
    id= Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    price_at_purchase = Column(Float, nullable=False)
    order = relationship('Order', back_populates='items')
    product = relationship('Product')