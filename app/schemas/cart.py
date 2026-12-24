from decimal import Decimal

from pydantic import BaseModel, Field


class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = Field(1, ge=1)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=1)


class CartItemRead(BaseModel):
    id: int
    product_id: int
    product_name: str
    unit_price: int
    quantity: int
    line_total: Decimal


class CartRead(BaseModel):
    id: int
    items: list[CartItemRead]
    total: Decimal