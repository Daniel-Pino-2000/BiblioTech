"""
Application entrypoint: builds the FastAPI app, configures CORS, and wires up
every router. Run with `uvicorn app.main:app --reload` (see README).
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database import Base, engine
from app.api.routers.auth import router as auth_router
from app.api.routers.users import router as users_router
from app.api.routers.ratings import router as ratings_router
from app.api.routers.wishlist import router as wishlists_router
from app.api.routers.books import router as books_router
from app.api.routers.author import router as author_router
from app.api.routers.cart import router as cart_router

app = FastAPI(
    title="BiblioTech API",
    description="A RESTful backend for an online technical bookstore: catalog browsing, "
    "authentication, shopping cart, wishlists, ratings and comments.",
    version="1.0.0",
)

# Allow the frontend (served from a different origin in dev/prod) to call the API.
# CORS_ORIGINS is a comma-separated list, e.g. "https://bibliotech-demo.onrender.com".
allowed_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers (controllers) with the application
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(author_router)
app.include_router(ratings_router)
app.include_router(wishlists_router)
app.include_router(books_router)
app.include_router(cart_router)

# Tables are managed via Alembic migrations (see /alembic). This is kept as a
# convenience fallback for quick local runs against a fresh database.
if os.getenv("AUTO_CREATE_TABLES", "false").lower() == "true":
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root() -> dict[str, str]:
    """Liveness check with no dependencies -- just confirms the process is up."""
    return {"message": "BiblioTech API running", "docs": "/docs"}


@app.get("/health", response_model=None)
def health() -> dict[str, str] | JSONResponse:
    """Readiness check: 200 if the database answers a query, 503 if not.

    Render's health check points here, so a deploy that can't reach the
    database never goes live. The error itself is not returned, since it can
    contain the database host and user.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ok"}
