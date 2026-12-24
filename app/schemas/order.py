from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class OrderItemRead(BaseModel):
    id: int
    product_id: int
    shop_id: int
    product_name: str
    unit_price: Decimal
    quantity: int

    class Config: orm_mode = True

class OrderRead(BaseModel):
    id: int
    status: str
    total: Decimal
    created_at: datetime
    items: list[OrderItemRead]

    class Config: orm_mode = True