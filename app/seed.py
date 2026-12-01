"""
Demo data for the hosted demo: a catalog of well-known technical books and a
shared, non-admin demo account, so a visitor can search and log in without
setting anything up.

It is idempotent: authors are matched by name and books by ISBN, so it can run
on every container start and only inserts what's missing. Prices and
copies_sold are made-up store data. Descriptions are short summaries written
for this project.

Usage:
    python -m app.seed            # no-op unless SEED_DEMO_DATA=true
    python -m app.seed --force    # seed regardless (e.g. a local database)
"""

import argparse
import os
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.database import SessionLocal
from app.models import Author, Book, User

# Public on purpose: the hosted frontend shows these on its login page. The
# account is never an admin, and seed() resets it on every run.
DEMO_USERNAME = "demo"
DEMO_PASSWORD = "bibliotech-demo"


@dataclass(frozen=True)
class SeedBook:
    isbn: str
    title: str
    author: tuple[str, str]  # (first_name, last_name) of the first-listed author
    publisher: str
    year: int
    genre: str
    price: str
    copies_sold: int
    description: str


CATALOG: tuple[SeedBook, ...] = (
    SeedBook("9780132350884", "Clean Code: A Handbook of Agile Software Craftsmanship",
             ("Robert C.", "Martin"), "Prentice Hall", 2008, "Craft", "39.99", 18500,
             "Naming, small functions, comments and error handling, illustrated by "
             "cleaning up real Java code step by step."),
    SeedBook("9780135957059", "The Pragmatic Programmer (20th Anniversary Edition)",
             ("David", "Thomas"), "Addison-Wesley", 2019, "Craft", "44.99", 16200,
             "Short, practical lessons on owning your craft: DRY, orthogonality, "
             "tracer bullets, testing and working with a team."),
    SeedBook("9781449373320", "Designing Data-Intensive Applications",
             ("Martin", "Kleppmann"), "O'Reilly Media", 2017, "Databases", "49.99", 21400,
             "How storage engines, replication, partitioning, transactions and stream "
             "processing work, and the trade-offs between them."),
    SeedBook("9781492056355", "Fluent Python (2nd Edition)",
             ("Luciano", "Ramalho"), "O'Reilly Media", 2022, "Python", "59.99", 12300,
             "Idiomatic Python through the data model: sequences, dicts, functions as "
             "objects, type hints, protocols and concurrency."),
    SeedBook("9780262046305", "Introduction to Algorithms (4th Edition)",
             ("Thomas H.", "Cormen"), "The MIT Press", 2022, "Algorithms", "89.99", 9800,
             "The standard reference on algorithm design and analysis, from sorting "
             "and graphs to dynamic programming and NP-completeness."),
    SeedBook("9780134757599", "Refactoring (2nd Edition)",
             ("Martin", "Fowler"), "Addison-Wesley", 2018, "Craft", "47.99", 11100,
             "A catalog of behavior-preserving code changes, with the code smells "
             "that call for them, shown in JavaScript."),
    SeedBook("9780201633610", "Design Patterns: Elements of Reusable Object-Oriented Software",
             ("Erich", "Gamma"), "Addison-Wesley", 1994, "Architecture", "54.99", 14700,
             "The original catalog of 23 object-oriented design patterns, from "
             "Factory and Observer to Strategy and Visitor."),
    SeedBook("9780735619678", "Code Complete (2nd Edition)",
             ("Steve", "McConnell"), "Microsoft Press", 2004, "Craft", "49.99", 10400,
             "An evidence-based handbook of software construction: design, variables, "
             "control flow, debugging and code quality."),
    SeedBook("9780201835953", "The Mythical Man-Month (Anniversary Edition)",
             ("Frederick P.", "Brooks"), "Addison-Wesley", 1995, "Craft", "34.99", 7600,
             "Essays on why adding people to a late software project makes it later, "
             "and other lessons from managing large systems."),
    SeedBook("9780134685991", "Effective Java (3rd Edition)",
             ("Joshua", "Bloch"), "Addison-Wesley", 2018, "Java", "49.99", 9300,
             "Ninety items of best practice for modern Java, covering generics, "
             "lambdas, streams, concurrency and API design."),
    SeedBook("9780321125217", "Domain-Driven Design",
             ("Eric", "Evans"), "Addison-Wesley", 2003, "Architecture", "64.99", 8200,
             "Modeling complex business domains in code with a ubiquitous language, "
             "aggregates and bounded contexts."),
    SeedBook("9781491929124", "Site Reliability Engineering",
             ("Betsy", "Beyer"), "O'Reilly Media", 2016, "DevOps", "44.99", 8900,
             "How Google runs production systems: error budgets, SLOs, on-call, "
             "postmortems and eliminating toil."),
    SeedBook("9781492040347", "Database Internals",
             ("Alex", "Petrov"), "O'Reilly Media", 2019, "Databases", "54.99", 5200,
             "Inside storage engines and distributed databases: B-trees, LSM trees, "
             "failure detection, replication and consensus."),
    SeedBook("9781098125974", "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow (3rd Edition)",
             ("Aurélien", "Géron"), "O'Reilly Media", 2022, "Machine Learning", "69.99", 15800,
             "A practical path from linear models and decision trees to deep neural "
             "networks, with runnable Python throughout."),
    SeedBook("9780262035613", "Deep Learning",
             ("Ian", "Goodfellow"), "The MIT Press", 2016, "Machine Learning", "79.99", 9100,
             "The mathematical foundations of deep learning, from linear algebra and "
             "optimization to convolutional and recurrent networks."),
    SeedBook("9781718502703", "Python Crash Course (3rd Edition)",
             ("Eric", "Matthes"), "No Starch Press", 2023, "Python", "39.99", 19800,
             "A fast, project-based introduction to Python: the basics, then a game, "
             "data visualizations and a Django web app."),
    SeedBook("9781593279929", "Automate the Boring Stuff with Python (2nd Edition)",
             ("Al", "Sweigart"), "No Starch Press", 2019, "Python", "34.99", 13600,
             "Python for everyday tasks: files, spreadsheets, PDFs, web scraping, "
             "email and scheduling scripts."),
    SeedBook("9781593279523", "The Linux Command Line (2nd Edition)",
             ("William", "Shotts"), "No Starch Press", 2019, "Systems", "39.99", 7400,
             "From the first shell prompt to writing bash scripts, covering files, "
             "permissions, processes and text tools."),
    SeedBook("9781617292231", "Grokking Algorithms",
             ("Aditya", "Bhargava"), "Manning", 2016, "Algorithms", "44.99", 12900,
             "An illustrated introduction to binary search, recursion, graphs, "
             "dynamic programming and other core algorithms."),
    SeedBook("9780321146533", "Test Driven Development: By Example",
             ("Kent", "Beck"), "Addison-Wesley", 2002, "Testing", "44.99", 6800,
             "The red-green-refactor cycle, worked through on two complete examples."),
    SeedBook("9780131177055", "Working Effectively with Legacy Code",
             ("Michael", "Feathers"), "Prentice Hall", 2004, "Testing", "49.99", 6100,
             "Techniques for getting untested code under test so it can be changed "
             "safely: seams, sprouts and characterization tests."),
    SeedBook("9781942788331", "Accelerate",
             ("Nicole", "Forsgren"), "IT Revolution Press", 2018, "DevOps", "29.99", 7900,
             "Research on what makes software delivery fast and stable, and the four "
             "key metrics for measuring it."),
    SeedBook("9781098166304", "AI Engineering",
             ("Chip", "Huyen"), "O'Reilly Media", 2025, "AI", "69.99", 11700,
             "Building applications on foundation models: evaluation, prompt "
             "engineering, RAG, agents, finetuning and inference optimization."),
    SeedBook("9781098107963", "Designing Machine Learning Systems",
             ("Chip", "Huyen"), "O'Reilly Media", 2022, "Machine Learning", "59.99", 8400,
             "Taking ML models to production: data engineering, feature engineering, "
             "deployment, monitoring and continual learning."),
    SeedBook("9781492052203", "Architecture Patterns with Python",
             ("Harry", "Percival"), "O'Reilly Media", 2020, "Python", "49.99", 4300,
             "Repository, unit of work, service layer and event-driven patterns, "
             "applied test-first to a Flask application."),
    SeedBook("9781098135508", "FastAPI: Modern Python Web Development",
             ("Bill", "Lubanovic"), "O'Reilly Media", 2023, "Python", "49.99", 3900,
             "Building web services with FastAPI, Pydantic and type hints, from "
             "routing and dependencies to data and testing."),
    SeedBook("9781492057611", "Learning SQL (3rd Edition)",
             ("Alan", "Beaulieu"), "O'Reilly Media", 2020, "Databases", "44.99", 6700,
             "SQL from the ground up: queries, joins, grouping, subqueries, "
             "transactions, indexes and analytic functions."),
    SeedBook("9781098110208", "Kubernetes: Up and Running (3rd Edition)",
             ("Brendan", "Burns"), "O'Reilly Media", 2022, "DevOps", "49.99", 5600,
             "Running applications on Kubernetes: pods, services, deployments, "
             "storage, security and operating clusters."),
)


def _ensure_demo_user(db: Session) -> None:
    """Create the shared demo account, or restore it if a visitor changed it."""
    user = db.scalars(select(User).where(User.username == DEMO_USERNAME)).first()
    if user is None:
        db.add(
            User(
                username=DEMO_USERNAME,
                hashed_password=hash_password(DEMO_PASSWORD),
                name="Demo Reader",
                email="demo@example.com",
                is_admin=False,
            )
        )
        return

    if not verify_password(DEMO_PASSWORD, user.hashed_password):
        user.hashed_password = hash_password(DEMO_PASSWORD)
    user.is_admin = False


def seed(db: Session) -> dict[str, int]:
    """Insert any missing authors/books and the demo account. Returns counts added."""
    authors: dict[tuple[str, str], Author] = {}
    authors_added = 0
    books_added = 0

    for item in CATALOG:
        first, last = item.author
        author = authors.get(item.author) or db.scalars(
            select(Author).where(Author.first_name == first, Author.last_name == last)
        ).first()
        if author is None:
            author = Author(first_name=first, last_name=last, publisher=item.publisher)
            db.add(author)
            authors_added += 1
        authors[item.author] = author

        if db.scalars(select(Book.id).where(Book.isbn == item.isbn)).first() is None:
            db.add(
                Book(
                    isbn=item.isbn,
                    title=item.title,
                    description=item.description,
                    price=Decimal(item.price),
                    genre=item.genre,
                    publisher=item.publisher,
                    year_published=item.year,
                    copies_sold=item.copies_sold,
                    author=author,
                )
            )
            books_added += 1

    _ensure_demo_user(db)
    db.commit()
    return {"authors": authors_added, "books": books_added}


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the demo catalog and demo account.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="seed even when SEED_DEMO_DATA is not 'true'",
    )
    args = parser.parse_args()

    if not args.force and os.getenv("SEED_DEMO_DATA", "false").lower() != "true":
        print("SEED_DEMO_DATA is not 'true'; skipping the demo seed.")
        return

    with SessionLocal() as db:
        added = seed(db)
    print(
        f"Demo seed: added {added['books']} books and {added['authors']} authors; "
        f"demo account '{DEMO_USERNAME}' is ready."
    )


if __name__ == "__main__":
    main()
