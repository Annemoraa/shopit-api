from fastapi import FastAPI

from app.routers import auth, catalog, shops

app = FastAPI(title="Shopit API")

app.include_router(auth.router)
app.include_router(shops.router)
app.include_router(catalog.router)


@app.get("/health")
def health():
    return {"status": "ok"}