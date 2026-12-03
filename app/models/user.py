from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.credit_card import CreditCard


class User(Base):
    """An account. is_admin gates catalog-write routes; there's no signup
    flag for it -- see scripts/make_admin.py."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Unique username used for login/identification
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)

    # Bcrypt password hash (never store or return the raw password)
    hashed_password: Mapped[str] = mapped_column(String(255))

    # Grants access to admin-only endpoints (catalog management)
    is_admin: Mapped[bool] = mapped_column(default=False)

    # Optional user information
    name: Mapped[str | None] = mapped_column(String(100))
    email: Mapped[str | None] = mapped_column(String(100))
    address: Mapped[str | None] = mapped_column(String(255))

    credit_cards: Mapped[list["CreditCard"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
