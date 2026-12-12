from sqlalchemy import Column, Integer, String, Text, Float
from app.core.database import Base

class Product(Base):
    __tablename__ = 'products'
    id= Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    category = Column(String, nullable=True)