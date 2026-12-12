from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List

class ProductCreate(BaseModel):
    name : str
    description : Optional[str] = None
    price : float = Field(gt=0)
    stock : int = Field(ge=0)
    category : Optional[str] = None

class ProductUpdate(BaseModel):
    name : Optional[str] = None
    description : Optional[str] = None
    price : float =Field(default=None, gt=0)
    stock : int = Field(default=None, ge=0)
    category : Optional[str] = None

class ProductResponse(BaseModel):
    id : int
    name : str
    description: Optional[str] = None
    price : float
    stock : int
    category : Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class PaginatedResponse(BaseModel):
    total: int
    page : int
    page_size: int
    items : List[ProductResponse]
