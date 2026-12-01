from sqlalchemy import func, select

from app.core.security import hash_password, verify_password
from app.models import Author, Book, User
from app.seed import CATALOG, DEMO_PASSWORD, DEMO_USERNAME, seed


def test_seed_is_idempotent(db_session):
    first = seed(db_session)
    second = seed(db_session)

    assert first["books"] == len(CATALOG)
    assert second == {"authors": 0, "books": 0}
    assert db_session.scalar(select(func.count()).select_from(Book)) == len(CATALOG)
    assert db_session.scalar(select(func.count()).select_from(Author)) == first["authors"]
    assert db_session.scalar(select(func.count()).select_from(User)) == 1


def test_demo_account_can_log_in_and_search(client, db_session):
    seed(db_session)

    login = client.post(
        "/auth/login", data={"username": DEMO_USERNAME, "password": DEMO_PASSWORD}
    )
    assert login.status_code == 200, login.text

    me = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {login.json()['access_token']}"}
    )
    assert me.json()["is_admin"] is False

    results = client.get("/books", params={"search": "python"}).json()
    assert results
    assert all("python" in book["title"].lower() for book in results)


def test_seed_restores_a_tampered_demo_account(db_session):
    seed(db_session)
    demo = db_session.scalars(select(User).where(User.username == DEMO_USERNAME)).one()
    demo.hashed_password = hash_password("someone-changed-it")
    demo.is_admin = True
    db_session.commit()

    seed(db_session)
    db_session.refresh(demo)

    assert verify_password(DEMO_PASSWORD, demo.hashed_password)
    assert demo.is_admin is False
