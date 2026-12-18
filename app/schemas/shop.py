from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ShopCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str | None = None
    currency: str = Field(default="USD", min_length=3, max_length=3)


class ShopRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    description: str | None
    logo_url: str | None
    currency: str
    created_at: datetime
class ShopUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = None
    currency: str | None = Field(default=None, min_length=3, max_length=3)