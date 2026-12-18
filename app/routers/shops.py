from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import (
    get_current_user,
    get_shop_or_404,
    require_shop_owner,
)
from app.models import Shop, ShopMember, User
from app.schemas.shop import ShopCreate, ShopRead, ShopUpdate
from app.utils import slugify

router = APIRouter(prefix="/shops", tags=["shops"])


@router.post("", response_model=ShopRead, status_code=201)
def create_shop(
    data: ShopCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    slug = slugify(data.name)
    if not slug:
        raise HTTPException(status_code=422, detail="Shop name needs letters or numbers")
    shop = Shop(
        name=data.name,
        slug=slug,
        description=data.description,
        currency=data.currency.upper(),
    )
    shop.members.append(ShopMember(user_id=user.id, role="owner"))
    db.add(shop)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A shop with this name already exists")
    db.refresh(shop)
    return shop


@router.get("", response_model=list[ShopRead])
def list_shops(db: Session = Depends(get_db)):
    return db.scalars(
        select(Shop).where(Shop.is_active.is_(True)).order_by(Shop.name)
    ).all()


# Must come before "/{slug}", or "mine" would be read as a slug
@router.get("/mine", response_model=list[ShopRead])
def my_shops(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return db.scalars(
        select(Shop)
        .join(ShopMember)
        .where(ShopMember.user_id == user.id, Shop.is_active.is_(True))
        .order_by(Shop.name)
    ).all()


@router.get("/{slug}", response_model=ShopRead)
def get_shop(shop: Shop = Depends(get_shop_or_404)):
    return shop


@router.patch("/{slug}", response_model=ShopRead)
def update_shop(
    data: ShopUpdate,
    shop: Shop = Depends(require_shop_owner),
    db: Session = Depends(get_db),
):
    changes = data.model_dump(exclude_unset=True)
    if changes.get("currency"):
        changes["currency"] = changes["currency"].upper()
    for field, value in changes.items():
        setattr(shop, field, value)
    db.commit()
    db.refresh(shop)
    return shop


@router.delete("/{slug}", status_code=204)
def delete_shop(
    shop: Shop = Depends(require_shop_owner),
    db: Session = Depends(get_db),
):
    shop.is_active = False
    db.commit()