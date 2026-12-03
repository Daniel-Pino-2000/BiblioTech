from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class CreditCard(Base):
    """A saved card, one user to many cards. Stores last4 only -- see the
    README's Security notes for why the full PAN never reaches this table."""

    __tablename__ = "credit_cards"

    # Primary key
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Foreign key linking credit card to a user
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    # Only the last 4 digits are retained; the full PAN is never persisted.
    last4: Mapped[str] = mapped_column(String(4))
    card_holder_name: Mapped[str] = mapped_column(String(100))
    exp_month: Mapped[int]
    exp_year: Mapped[int]

    # Relationship back to the User model
    user: Mapped["User"] = relationship(back_populates="credit_cards")
