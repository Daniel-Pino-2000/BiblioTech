"""
Database connectivity: builds the SQLAlchemy engine/session factory from
environment variables and defines the declarative Base every model inherits
from. Imported by app.main, Alembic (alembic/env.py), and every service that
needs a DB session.
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Load environment variables from .env file
load_dotenv()


def _database_url_from_parts() -> str:
    """Build a MySQL URL from the individual DB_* variables (local development)."""
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    name = os.getenv("DB_NAME", "bibliotech")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}"


# DATABASE_URL takes precedence (Docker, CI, production); otherwise build a
# MySQL URL from the individual DB_* variables for local development.
DATABASE_URL: str = os.getenv("DATABASE_URL") or _database_url_from_parts()

# Create SQLAlchemy engine (manages DB connections). pool_pre_ping replaces
# connections the server closed while idle; pool_recycle retires them before
# hosted MySQL/TiDB idle timeouts would.
engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=300)

# Session factory used to create per-request DB sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all ORM models
class Base(DeclarativeBase):
    pass

# Provides a database session for each request
def get_db():
    """
    FastAPI dependency that yields one Session per request and always closes
    it afterwards, even if the endpoint raises. Superseded by app.api.deps.get_db
    in practice (routers import from there so auth deps share the same module),
    but kept here since Alembic and ad-hoc scripts import SessionLocal directly.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
