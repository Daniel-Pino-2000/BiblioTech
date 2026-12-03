from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Wishlist(Base):
    """A named list of books. Capped at 3 per user (enforced in wishlist_service,
    not here -- SQLAlchemy models hold schema, not business rules)."""

    __tablename__ = "wishlists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    # Always set by the app; nullable=True matches the initial migration.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(100))
