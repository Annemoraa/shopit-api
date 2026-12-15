# Shopit database schema

Shopit is a multi-shop platform: businesses create shops and sell products, and customers use one account across all shops. One shared database; shop-owned tables carry a shop_id.

## Platform tables
- users: id, email (unique), password_hash, full_name, role (customer or platform_admin), created_at
- shops: id, name, slug (unique), description, logo_url, currency, is_active, created_at
- shop_members: id, shop_id, user_id, role (owner or staff), unique (shop_id, user_id)
- addresses: id, user_id, full_name, phone, line1, line2, city, postal_code, is_default

## Shop-owned tables
- categories: id, shop_id, name, slug, unique (shop_id, slug)
- products: id, shop_id, category_id, name, description, price, stock, image_url, is_featured, is_active, created_at
- carts: id, shop_id, user_id, created_at, unique (user_id, shop_id)
- cart_items: id, cart_id, product_id, quantity, unique (cart_id, product_id)
- orders: id, shop_id, user_id, address_id, status, total, created_at
- order_items: id, order_id, product_id, quantity, unit_price
- payments: id, order_id, provider, amount, status, reference, created_at
- order_status_history: id, order_id, status, note, changed_at

## Relationships
- user has many addresses, many carts (one per shop) and many orders
- shop has many members, categories, products and orders
- a user becomes a merchant through a shop_members row
- category has many products
- cart has many cart_items; cart_item belongs to one product
- order has many order_items, payments and status history rows

## Multi-tenancy rules
- Every query on shop-owned data filters by shop_id
- Every merchant action checks the user is a member of that shop
- Tests must prove a member of shop A cannot read or change shop B's data

## Design decisions
- Prices use NUMERIC(10,2), never floats
- order_items.unit_price is copied at purchase so old orders never change
- Products are deactivated with is_active, not deleted
- order_status_history stores the full tracking timeline
- Only password hashes are stored, never passwords
- Only the payment provider's reference is stored, never card details

## Build order
Week 1: users, shops, shop_members, categories, products. Week 2: login, carts, orders, merchant-only endpoints.