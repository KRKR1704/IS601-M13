# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
from types import SimpleNamespace
from datetime import datetime, timezone, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.token import TokenType


def test_template_pages_render():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers.get("content-type", "")

    r = client.get("/register")
    assert r.status_code == 200
    assert "Register" in r.text or "Create Account" in r.text

    r = client.get("/login")
    assert r.status_code == 200
    assert "Login" in r.text or "Welcome Back" in r.text


def test_alias_post_register_and_login(monkeypatch):
    client = TestClient(app)
    def fake_register(user_create, db):
        now = datetime.now(timezone.utc)
        return SimpleNamespace(id="00000000-0000-0000-0000-000000000000", username=user_create.username, email=user_create.email, first_name=user_create.first_name, last_name=user_create.last_name, is_active=True, is_verified=False, created_at=now, updated_at=now)

    monkeypatch.setattr("app.main.register", fake_register)

    reg_payload = {
        "username": "alias_user",
        "email": "alias@example.com",
        "first_name": "Alias",
        "last_name": "User",
        "password": "SecurePass123!",
        "confirm_password": "SecurePass123!",
    }

    r = client.post("/register", json=reg_payload)
    assert r.status_code == 201
    body = r.json()
    assert body.get("username") == "alias_user"
    def fake_authenticate(db, username, password):
        user = SimpleNamespace(id="11111111-1111-1111-1111-111111111111", username=username, email="x@example.com", first_name="X", last_name="Y", is_active=True, is_verified=True)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
        return {"access_token": "atoken", "refresh_token": "rtoken", "user": user, "expires_at": expires_at}

    monkeypatch.setattr("app.main.User.authenticate", fake_authenticate)

    login_payload = {"username": "alias_user", "password": "SecurePass123!"}
    r = client.post("/login", json=login_payload)
    assert r.status_code == 200
    data = r.json()
    assert data.get("access_token") == "atoken"
