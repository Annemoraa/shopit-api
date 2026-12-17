from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_shop_or_404
from app.models import Shop, ShopMember, User
from app.schemas.shop import ShopCreate, ShopRead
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


@router.get("/{slug}", response_model=ShopRead)
def get_shop(shop: Shop = Depends(get_shop_or_404)):
    return shop