from pydantic import BaseModel, Field, ConfigDict
from app.products.schemas import ProductResponse

class CartAdd(BaseModel):
    product_id : int
    quantity : int = Field(gt=0)

class CartUpdate(BaseModel):
    quantity : int = Field(gt=0)

class CartItemResponse(BaseModel):
    id: int
    product_id : int
    quantity : int
    product : ProductResponse

    model_config = ConfigDict(from_attributes=True)