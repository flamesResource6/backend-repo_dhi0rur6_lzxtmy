from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime

# Clothing store data models

class Money(BaseModel):
    amount: float = Field(ge=0)
    currency: str = Field(default="ZAR", description="Currency code, default ZAR for South Africa")

class Product(BaseModel):
    name: str
    description: Optional[str] = None
    price: Money
    category: str
    images: List[str] = []
    sizes: List[str] = []  # XS, S, M, L, XL
    colors: List[str] = []
    in_stock: bool = True
    tags: List[str] = []

class CartItem(BaseModel):
    product_id: str
    quantity: int = Field(ge=1, default=1)
    size: Optional[str] = None
    color: Optional[str] = None

class Order(BaseModel):
    items: List[CartItem]
    total: Money
    customer_name: str
    customer_email: EmailStr
    shipping_address: str
    status: str = Field(default="pending")  # pending, paid, shipped, delivered
    payment_method: str = Field(default="card")  # card, eft
    created_at: Optional[datetime] = None

class PaymentIntent(BaseModel):
    amount: float = Field(ge=1)
    currency: str = Field(default="ZAR")
    provider: str = Field(default="fakepay")
