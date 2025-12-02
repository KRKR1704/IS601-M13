# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
import importlib
import sys
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

from app import main as app_main


def make_request_with_headers(headers: dict):
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": [(k.encode(), v.encode()) for k, v in headers.items()],
    }

    async def receive():
        return {"type": "http.request"}

    return Request(scope, receive)


def test_extract_token_from_authorization_header():
    from app.auth.dependencies import _extract_token_from_request

    req = make_request_with_headers({"authorization": "Bearer token-123"})
    assert _extract_token_from_request(req) == "token-123"


def test_extract_token_from_cookie_bearer():
    from app.auth.dependencies import _extract_token_from_request

    req = make_request_with_headers({"cookie": "access_token=Bearer cookie-token"})
    assert _extract_token_from_request(req) == "cookie-token"


def test_extract_token_from_cookie_raw():
    from app.auth.dependencies import _extract_token_from_request

    req = make_request_with_headers({"cookie": "access_token=raw-token"})
    assert _extract_token_from_request(req) == "raw-token"


def test_extract_token_none():
    from app.auth.dependencies import _extract_token_from_request

    req = make_request_with_headers({})
    assert _extract_token_from_request(req) is None


def test_get_current_user_token_kwarg(monkeypatch):
    from app.auth.dependencies import get_current_user
    from app.schemas.user import UserResponse

    sample = {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "username": "u",
        "email": "e@example.com",
        "first_name": "F",
        "last_name": "L",
        "is_active": True,
        "is_verified": False,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    monkeypatch.setattr("app.models.user.User.verify_token", lambda t: sample)
    user = get_current_user(token="any")
    assert isinstance(user, UserResponse)
    assert user.username == "u"


def test_get_current_user_token_uuid_branch(monkeypatch):
    """Call get_current_user with a token that verifies to a UUID to cover that branch."""
    import uuid
    from app.auth.dependencies import get_current_user
    from app.schemas.user import UserResponse

    sample_uuid = uuid.UUID("123e4567-e89b-12d3-a456-426614174000")
    monkeypatch.setattr("app.models.user.User.verify_token", lambda t: sample_uuid)
    user = get_current_user(token="any")
    assert isinstance(user, UserResponse)
    assert str(user.id) == str(sample_uuid)


def test_get_current_user_no_token_raises():
    """Calling get_current_user with no token or request should raise 401 Not authenticated."""
    from fastapi import HTTPException, status
    from app.auth.dependencies import get_current_user

    import pytest

    with pytest.raises(HTTPException) as exc:
        get_current_user()

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.value.detail == "Not authenticated"


def test_login_json_handles_bad_expires(monkeypatch):
    """Trigger the exception path that sets `max_age = None` in `login_json`."""
    client = TestClient(app_main.app)

    def fake_auth(db, username, password):
        U = type("U", (), {})()
        U.id = "123e4567-e89b-12d3-a456-426614174000"
        U.username = username
        U.email = "e@example.com"
        U.first_name = "F"
        U.last_name = "L"
        U.is_active = True
        U.is_verified = False

        return {
            "access_token": "at",
            "refresh_token": "rt",
            "expires_at": datetime.utcnow(),
            "user": U,
        }

    monkeypatch.setattr("app.models.user.User.authenticate", fake_auth)

    class DummyDateTime:
        timezone = timezone

        @staticmethod
        def now(tz=None):
            raise RuntimeError("boom")

        @staticmethod
        def utcnow():
            return datetime.utcnow()

    monkeypatch.setattr(app_main, "datetime", DummyDateTime)

    resp = client.post("/auth/login", json={"username": "validuser", "password": "SecurePass123!"})
    assert resp.status_code == 200


def test_favicon_and_dashboard(monkeypatch):
    client = TestClient(app_main.app)

    r = client.get("/favicon.ico")
    assert r.status_code in (200, 307, 308)
    r2 = client.head("/favicon.ico")
    assert r2.status_code in (200, 307, 308)

    from app.schemas.user import UserResponse

    dummy = UserResponse(
        id="123e4567-e89b-12d3-a456-426614174000",
        username="u",
        email="e@example.com",
        first_name="F",
        last_name="L",
        is_active=True,
        is_verified=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    # Monkeypatch both resolution functions so dashboard_page can call them directly
    monkeypatch.setattr(app_main, "get_current_user", lambda request=None: dummy)
    monkeypatch.setattr(app_main, "get_current_active_user", lambda current_user=None: dummy)
    r3 = client.get("/dashboard")
    assert r3.status_code == 200
