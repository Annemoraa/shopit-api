from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user      # <- check this name
from app.models import Cart, CartItem, Product
from app.queries import public_products_query
from app.schemas.cart import CartItemAdd, CartItemUpdate, CartRead

router = APIRouter(prefix="/cart", tags=["cart"])


def get_or_create_cart(db: Session, user) -> Cart:
    cart = db.query(Cart).filter(Cart.user_id == user.id).first()
    if not cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def serialize(cart: Cart) -> dict:
    items = []
    total = 0
    for item in cart.items:
        line_total = item.product.price * item.quantity
        total += line_total
        items.append(
            {
                "id": item.id,
                "product_id": item.product_id,
                "product_name": item.product.name,
                "unit_price": item.product.price,
                "quantity": item.quantity,
                "line_total": line_total,
            }
        )
    return {"id": cart.id, "items": items, "total": total}


@router.get("", response_model=CartRead)
def view_cart(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return serialize(get_or_create_cart(db, user))


@router.post("/items", response_model=CartRead)
def add_item(
    data: CartItemAdd,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    # only active products from active shops can be added
    product = (
        public_products_query(db).filter(Product.id == data.product_id).first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    cart = get_or_create_cart(db, user)
    item = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id, CartItem.product_id == product.id)
        .first()
    )
    if item:
        item.quantity += data.quantity
    else:
        db.add(CartItem(cart_id=cart.id, product_id=product.id, quantity=data.quantity))
    db.commit()
    db.refresh(cart)
    return serialize(cart)


def get_own_item(db: Session, user, item_id: int) -> CartItem:
    item = (
        db.query(CartItem)
        .join(Cart, CartItem.cart_id == Cart.id)
        .filter(CartItem.id == item_id, Cart.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    return item


@router.patch("/items/{item_id}", response_model=CartRead)
def update_item(
    item_id: int,
    data: CartItemUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    item = get_own_item(db, user, item_id)
    item.quantity = data.quantity
    db.commit()
    cart = get_or_create_cart(db, user)
    db.refresh(cart)
    return serialize(cart)


@router.delete("/items/{item_id}", response_model=CartRead)
def remove_item(
    item_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    item = get_own_item(db, user, item_id)
    db.delete(item)
    db.commit()
    cart = get_or_create_cart(db, user)
    db.refresh(cart)
    return serialize(cart)