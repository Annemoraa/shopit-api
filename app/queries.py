# app/queries.py
from sqlalchemy.orm import Session

from app.models import Product, Shop  # adjust to your import path


def public_products_query(
    db: Session,
    shop_slug: str | None = None,
    q: str | None = None,
    category_id: int | None = None,
):
    query = (
        db.query(Product)
        .join(Shop, Product.shop_id == Shop.id)
        .filter(Product.deleted_at.is_(None), Shop.deleted_at.is_(None))
    )
    if shop_slug:
        query = query.filter(Shop.slug == shop_slug)
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    return query