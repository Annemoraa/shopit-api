import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Shop, ShopMember, User
from app.security import ALGORITHM, SECRET_KEY

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise credentials_error
    user = db.get(User, user_id)
    if user is None:
        raise credentials_error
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


def require_shop_owner(
    shop: Shop = Depends(get_shop_or_404),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Shop:
    member = db.scalar(
        select(ShopMember).where(
            ShopMember.shop_id == shop.id,
            ShopMember.user_id == user.id,
            ShopMember.role == "owner",
        )
    )
    if member is None:
        raise HTTPException(
            status_code=403, detail="Only the shop owner can do this"
        )
    return shop