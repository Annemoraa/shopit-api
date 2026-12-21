from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str | None = None
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    category_id: int | None = None
    image_url: str | None = None
    is_featured: bool = False


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shop_id: int
    category_id: int | None
    name: str
    description: str | None
    price: Decimal
    stock: int
    image_url: str | None
    is_featured: bool
    is_active: bool
    created_at: datetime


class ProductPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ProductRead]


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    stock: int | None = Field(default=None, ge=0)
    image_url: str | None = Field(default=None, max_length=500)
    is_featured: bool | None = None
    category_id: int | None = None


class ProductPublic(BaseModel):
    id: int
    shop_id: int
    category_id: int | None = None
    name: str
    description: str | None = None
    price: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)