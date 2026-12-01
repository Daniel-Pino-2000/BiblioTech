from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.book import Book


class Rating(Base):
    """A user's 0-5 rating of a book. One per (user, book) pair -- rating_service
    updates the existing row instead of inserting a second one on a re-rate."""

    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))

    rating: Mapped[int]

    # Filled in by the database on insert.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=True,
    )

    book: Mapped["Book"] = relationship(back_populates="ratings")
