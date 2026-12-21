from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product
from app.queries import public_products_query
from app.schemas.catalog import ProductPublic

router = APIRouter(tags=["public"])


@router.get("/products", response_model=list[ProductPublic])
def browse_products(
    q: str | None = None,
    category_id: int | None = None,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = public_products_query(db, q=q, category_id=category_id)
    return query.order_by(Product.id.desc()).limit(limit).offset(offset).all()


@router.get("/shops/{slug}/products", response_model=list[ProductPublic])
def list_shop_products(
    slug: str,
    q: str | None = None,
    category_id: int | None = None,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = public_products_query(db, shop_slug=slug, q=q, category_id=category_id)
    return query.order_by(Product.id.desc()).limit(limit).offset(offset).all()


@router.get("/shops/{slug}/products/{product_id}", response_model=ProductPublic)
def get_shop_product(slug: str, product_id: int, db: Session = Depends(get_db)):
    product = (
        public_products_query(db, shop_slug=slug)
        .filter(Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product