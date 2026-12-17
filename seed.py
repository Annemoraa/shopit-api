from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Category, Product, Shop, ShopMember, User
from app.utils import slugify

SAMPLE = [
    {
        "owner": ("glamyke200@example.com", "Glamifyke Test"),
        "shop": ("Glamify_ke Cosmetic", "Skin care and beauty products"),
        "categories": {
            "Skin Care": [
                ("Hydrating face cleanser", "18.00", 40),
                ("Vitamin C serum", "28.00", 25),
                ("Daily moisturizer SPF 30", "22.50", 35),
            ],
            "Makeup": [
                ("Matte lipstick", "14.00", 60),
                ("Liquid foundation", "26.00", 30),
                ("Eyeshadow palette", "32.00", 20),
            ],
            "Body Care": [
                ("Shea body butter", "16.00", 45),
                ("Exfoliating body scrub", "15.50", 28),
            ],
        },
    },
    {
        "owner": ("cloutflair001@gmail.com", "Clout Fashion Flair"),
        "shop": ("Clout Fashion Flair", "Trendy clothing line for everyday style"),
        "categories": {
            "Tops": [
                ("Oversized graphic tee", "16.00", 50),
                ("Ribbed crop top", "14.50", 40),
                ("Satin button-up blouse", "26.00", 25),
            ],
            "Dresses": [
                ("Floral midi dress", "38.00", 20),
                ("Bodycon mini dress", "32.00", 18),
            ],
            "Bottoms": [
                ("High-waist wide-leg jeans", "34.00", 30),
                ("Pleated midi skirt", "28.00", 22),
            ],
        },
    },
]


def main():
    db = SessionLocal()
    try:
        for entry in SAMPLE:
            email, full_name = entry["owner"]
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                # Placeholder only: real registration with Argon2 comes next.
                user = User(
                    email=email, full_name=full_name, password_hash="seed-placeholder"
                )
                db.add(user)
                db.flush()

            shop_name, description = entry["shop"]
            slug = slugify(shop_name)
            if db.scalar(select(Shop).where(Shop.slug == slug)):
                print(f"Skipping {shop_name}: already exists")
                continue

            shop = Shop(name=shop_name, slug=slug, description=description)
            shop.members.append(ShopMember(user_id=user.id, role="owner"))
            db.add(shop)
            db.flush()

            for category_name, products in entry["categories"].items():
                category = Category(
                    shop_id=shop.id, name=category_name, slug=slugify(category_name)
                )
                db.add(category)
                db.flush()
                for name, price, stock in products:
                    db.add(
                        Product(
                            shop_id=shop.id,
                            category_id=category.id,
                            name=name,
                            price=Decimal(price),
                            stock=stock,
                        )
                    )
        db.commit()

        for user in db.scalars(select(User).order_by(User.id)):
            print(f"User id {user.id}: {user.email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()