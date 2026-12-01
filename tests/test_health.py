from sqlalchemy import create_engine

import app.main
from tests.conftest import engine as test_engine


def test_health_ok_when_database_reachable(client, monkeypatch):
    monkeypatch.setattr(app.main, "engine", test_engine)

    resp = client.get("/health")

    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_health_503_without_leaking_error_details(client, monkeypatch):
    unreachable = create_engine("mysql+pymysql://user:hunter2@127.0.0.1:1/nope")
    monkeypatch.setattr(app.main, "engine", unreachable)

    resp = client.get("/health")

    assert resp.status_code == 503
    assert resp.json() == {"status": "unavailable"}
    assert "hunter2" not in resp.text
