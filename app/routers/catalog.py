from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import (
    get_shop_or_404,
    require_shop_member,
    require_shop_owner,
)
from app.models import Category, Product, Shop
from app.schemas.catalog import (
    CategoryCreate,
    CategoryRead,
    ProductCreate,
    ProductPage,
    ProductRead,
    ProductUpdate,
)
from app.utils import slugify

router = APIRouter(prefix="/shops/{slug}", tags=["catalog"])


@router.post("/categories", response_model=CategoryRead, status_code=201)
def create_category(
    data: CategoryCreate,
    shop: Shop = Depends(require_shop_member),
    db: Session = Depends(get_db),
):
    category = Category(shop_id=shop.id, name=data.name, slug=slugify(data.name))
    db.add(category)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Category already exists in this shop")
    db.refresh(category)
    return category


@router.get("/categories", response_model=list[CategoryRead])
def list_categories(
    shop: Shop = Depends(get_shop_or_404), db: Session = Depends(get_db)
):
    return db.scalars(
        select(Category).where(Category.shop_id == shop.id).order_by(Category.name)
    ).all()


@router.post("/products", response_model=ProductRead, status_code=201)
def create_product(
    data: ProductCreate,
    shop: Shop = Depends(require_shop_member),
    db: Session = Depends(get_db),
):
    if data.category_id is not None:
        category = db.scalar(
            select(Category).where(
                Category.id == data.category_id, Category.shop_id == shop.id
            )
        )
        if category is None:
            raise HTTPException(status_code=422, detail="Category not found in this shop")
    product = Product(shop_id=shop.id, **data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/products", response_model=ProductPage)
def list_products(
    search: str | None = None,
    category_id: int | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    shop: Shop = Depends(get_shop_or_404),
    db: Session = Depends(get_db),
):
    conditions = [Product.shop_id == shop.id, Product.is_active.is_(True)]
    if search:
        conditions.append(Product.name.ilike(f"%{search}%"))
    if category_id is not None:
        conditions.append(Product.category_id == category_id)

    total = db.scalar(select(func.count()).select_from(Product).where(*conditions))
    items = db.scalars(
        select(Product)
        .where(*conditions)
        .order_by(Product.id)
        .limit(limit)
        .offset(offset)
    ).all()
    return {"total": total, "limit": limit, "offset": offset, "items": items}


@router.get("/products/{product_id}", response_model=ProductRead)
def get_product(
    product_id: int,
    shop: Shop = Depends(get_shop_or_404),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product).where(
            Product.id == product_id,
            Product.shop_id == shop.id,
            Product.is_active.is_(True),
        )
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.patch("/products/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int,
    data: ProductUpdate,
    shop: Shop = Depends(require_shop_member),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product).where(
            Product.id == product_id,
            Product.shop_id == shop.id,
            Product.is_active.is_(True),
        )
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    changes = data.model_dump(exclude_unset=True)
    category_id = changes.get("category_id")
    if category_id is not None:
        category = db.scalar(
            select(Category).where(
                Category.id == category_id, Category.shop_id == shop.id
            )
        )
        if category is None:
            raise HTTPException(status_code=422, detail="Category not found in this shop")
    for field, value in changes.items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.delete("/products/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    shop: Shop = Depends(require_shop_owner),
    db: Session = Depends(get_db),
):
    product = db.scalar(
        select(Product).where(
            Product.id == product_id,
            Product.shop_id == shop.id,
            Product.is_active.is_(True),
        )
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    product.is_active = False
    db.commit()