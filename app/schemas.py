from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ShopCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None


class ShopOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ShopCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(
        min_length=2, max_length=120, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
    )
    description: str | None = None


class ShopOut(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)