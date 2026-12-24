# app/main.py
from app.routers import auth, shops, catalog, public, cart, orders
from app.routers import auth, shops, catalog, public, cart
from fastapi import FastAPI

from app.routers import auth, shops, catalog, public

app = FastAPI(title="Shopit API")


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(shops.router)
app.include_router(catalog.router)
app.include_router(public.router)
app.include_router(cart.router)
app.include_router(orders.router)