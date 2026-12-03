from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DECIMAL, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.author import Author
    from app.models.rating import Rating


class Book(Base):
    """
    Represents a book entity in the system.

    This table stores all relevant information about books, including
    their metadata (title, genre, publisher), pricing, and relationships
    to authors and ratings.
    """
    __tablename__ = "books"

    # Primary key: unique identifier for each book
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # International Standard Book Number (must be unique)
    isbn: Mapped[str] = mapped_column(String(20), unique=True)

    # Title of the book
    title: Mapped[str] = mapped_column(String(255))

    # Optional description or summary of the book
    description: Mapped[str | None] = mapped_column(Text)

    # Price of the book (up to 10 digits, 2 decimal places)
    price: Mapped[Decimal] = mapped_column(DECIMAL(10, 2))

    # Genre/category of the book (e.g., Fiction, Science, etc.)
    genre: Mapped[str | None] = mapped_column(String(100))

    # Publisher name
    publisher: Mapped[str | None] = mapped_column(String(100))

    # Year the book was published
    year_published: Mapped[int | None]

    # Total number of copies sold. Always set by the ORM (default 0); the
    # column stays nullable to match the initial migration.
    copies_sold: Mapped[int] = mapped_column(default=0, nullable=True)

    # Foreign key referencing the Author table
    # If the author is deleted, this field is set to NULL
    author_id: Mapped[int | None] = mapped_column(
        ForeignKey("authors.id", ondelete="SET NULL")
    )

    # Relationship to Author model (one author -> many books)
    author: Mapped["Author | None"] = relationship(back_populates="books")

    # Relationship to Rating model (one book -> many ratings)
    ratings: Mapped[list["Rating"]] = relationship(back_populates="book")
