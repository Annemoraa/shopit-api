from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Shop, ShopMember, User


def get_current_user(
    x_user_id: int = Header(...), db: Session = Depends(get_db)
) -> User:
    # TEMPORARY: real login arrives in Week 2. Never ship this.
    user = db.get(User, x_user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Unknown user")
    return user


def get_shop_or_404(slug: str, db: Session = Depends(get_db)) -> Shop:
    shop = db.scalar(
        select(Shop).where(Shop.slug == slug, Shop.is_active.is_(True))
    )
    if shop is None:
        raise HTTPException(status_code=404, detail="Shop not found")
    return shop


def require_shop_member(
    shop: Shop = Depends(get_shop_or_404),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Shop:
    member = db.scalar(
        select(ShopMember).where(
            ShopMember.shop_id == shop.id, ShopMember.user_id == user.id
        )
    )
    if member is None:
        raise HTTPException(
            status_code=403, detail="You are not a member of this shop"
        )
    return shop