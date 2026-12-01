from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.book import Book

# Several columns below are typed as non-optional because the app always sets
# them, but keep nullable=True so the table definition matches the initial
# migration exactly.


class ShoppingCart(Base):
    """One per user, created lazily on first cart access (see cart_service.get_user_cart)."""

    __tablename__ = "shopping_carts"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(unique=True, nullable=True)

    items: Mapped[list["CartItem"]] = relationship(
        back_populates="cart",
        cascade="all, delete-orphan",
        order_by="desc(CartItem.cart_id)",
    )


class CartItem(Base):
    """One row per distinct book in a cart; quantity tracks repeat adds instead
    of inserting duplicate rows."""

    __tablename__ = "cart_items"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    cart_id: Mapped[int] = mapped_column(ForeignKey("shopping_carts.id"), nullable=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(default=1, nullable=True)

    cart: Mapped["ShoppingCart"] = relationship(back_populates="items")
    book: Mapped["Book"] = relationship()
