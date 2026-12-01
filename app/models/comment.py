from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base


class Comment(Base):
    """A freeform comment on a book. Unlike Rating, a user can leave any
    number of comments on the same book -- there's no uniqueness constraint."""

    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))

    comment: Mapped[str] = mapped_column(Text)

    # Filled in by the database on insert.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=True,
    )
