from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Cart, Order, OrderItem, Product
from app.queries import public_products_query
from app.schemas.order import OrderRead

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=201)
def checkout(db: Session = Depends(get_db), user=Depends(get_current_user)):
    cart = db.query(Cart).filter(Cart.user_id == user.id).first()
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Your cart is empty")

    order = Order(user_id=user.id, status="pending", total=0)
    total = 0

    for item in cart.items:
        # re-check that the product and its shop are still active
        product = (
            public_products_query(db).filter(Product.id == item.product_id).first()
        )
        if not product:
            raise HTTPException(
                status_code=400,
                detail=f"'{item.product.name}' is no longer available. Remove it from your cart.",
            )
        total += product.price * item.quantity
        order.items.append(
            OrderItem(
                product_id=product.id,
                shop_id=product.shop_id,
                product_name=product.name,
                unit_price=product.price,
                quantity=item.quantity,
            )
        )

    order.total = total
    db.add(order)
    for item in list(cart.items):
        db.delete(item)          # empty the cart in the same transaction
    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=list[OrderRead])
def my_orders(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return (
        db.query(Order)
        .filter(Order.user_id == user.id)
        .order_by(Order.id.desc())
        .all()
    )


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.user_id == user.id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order