from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserOut(UserBase):
    id: int
    role: str
    model_config = ConfigDict(from_attributes=True)

class ProductBase(BaseModel):
    name: str
    sku: str
    price: float
    stock: int
    description: Optional[str] = None

class ProductCreate(ProductBase):
    pass

class ProductOut(ProductBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class SaleItemBase(BaseModel):
    product_id: int
    quantity: int

class SaleItemCreate(SaleItemBase):
    pass

class SaleItemOut(SaleItemBase):
    id: int
    unit_price: float
    product_name: Optional[str]
    model_config = ConfigDict(from_attributes=True)

class SaleCreate(BaseModel):
    items: List[SaleItemCreate]

class SaleOut(BaseModel):
    id: int
    created_at: datetime
    total: float
    items: List[SaleItemOut]
    model_config = ConfigDict(from_attributes=True)

class AccountBase(BaseModel):
    description: str
    amount: float
    due_date: datetime
    account_type: str

class AccountCreate(AccountBase):
    pass

class AccountOut(AccountBase):
    id: int
    status: str
    model_config = ConfigDict(from_attributes=True)
