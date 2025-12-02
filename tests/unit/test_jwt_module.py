# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
import asyncio
import secrets
import uuid
from datetime import timedelta

import pytest
from jose import JWTError
from fastapi import HTTPException

from app.auth import jwt as jwt_module
from app.schemas.token import TokenType


def test_create_token_encode_exception(monkeypatch):
    # Force jwt.encode to raise to exercise the except branch in create_token
    def fake_encode(*args, **kwargs):
        raise Exception("encode-failure")

    monkeypatch.setattr(jwt_module.jwt, "encode", fake_encode)

    with pytest.raises(HTTPException) as exc:
        jwt_module.create_token("user-1", TokenType.ACCESS)
    assert exc.value.status_code == 500


def test_decode_token_wrong_type():
    # Create an access token and try to decode it as a refresh token
    token = jwt_module.create_token("user-2", TokenType.ACCESS)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(jwt_module.decode_token(token, TokenType.REFRESH))
    assert exc.value.status_code == 401


def test_decode_token_blacklisted(monkeypatch):
    token = jwt_module.create_token("user-3", TokenType.ACCESS)

    async def fake_is_blacklisted(jti):
        return True

    monkeypatch.setattr(jwt_module, "is_blacklisted", fake_is_blacklisted)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(jwt_module.decode_token(token, TokenType.ACCESS))
    assert exc.value.status_code == 401


def test_decode_token_expired():
    # Create an already-expired token
    token = jwt_module.create_token("user-4", TokenType.ACCESS, expires_delta=timedelta(seconds=-10))

    with pytest.raises(HTTPException) as exc:
        asyncio.run(jwt_module.decode_token(token, TokenType.ACCESS))
    assert exc.value.status_code == 401


def test_decode_token_invalid_token():
    with pytest.raises(HTTPException) as exc:
        asyncio.run(jwt_module.decode_token("not-a-token", TokenType.ACCESS))
    assert exc.value.status_code == 401


class FakeQuery:
    def __init__(self, result):
        self._result = result

    def filter(self, *args, **kwargs):
        return self

    def first(self):
        return self._result


class FakeDB:
    def __init__(self, result):
        self._result = result

    def query(self, model):
        return FakeQuery(self._result)


def test_get_current_user_not_found(monkeypatch):
    payload = {"sub": str(uuid.uuid4()), "type": TokenType.ACCESS.value, "jti": "x"}

    async def fake_decode(token, token_type, verify_exp=True):
        return payload

    monkeypatch.setattr(jwt_module, "decode_token", fake_decode)

    fake_db = FakeDB(None)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(jwt_module.get_current_user(token="t", db=fake_db))
    # outer except wraps many errors as 401
    assert exc.value.status_code == 401


def test_get_current_user_inactive(monkeypatch):
    payload = {"sub": str(uuid.uuid4()), "type": TokenType.ACCESS.value, "jti": "x"}

    async def fake_decode(token, token_type, verify_exp=True):
        return payload

    monkeypatch.setattr(jwt_module, "decode_token", fake_decode)

    user = type("U", (), {})()
    user.id = uuid.UUID(payload["sub"])
    user.is_active = False

    fake_db = FakeDB(user)

    with pytest.raises(HTTPException) as exc:
        asyncio.run(jwt_module.get_current_user(token="t", db=fake_db))
    assert exc.value.status_code == 401


def test_get_current_user_success(monkeypatch):
    payload = {"sub": str(uuid.uuid4()), "type": TokenType.ACCESS.value, "jti": "x"}

    async def fake_decode(token, token_type, verify_exp=True):
        return payload

    monkeypatch.setattr(jwt_module, "decode_token", fake_decode)

    user = type("U", (), {})()
    user.id = uuid.UUID(payload["sub"])
    user.is_active = True
    user.username = "ok"

    fake_db = FakeDB(user)

    result = asyncio.run(jwt_module.get_current_user(token="t", db=fake_db))
    assert result.username == "ok"


def test_password_encode_exception_paths():
    """Simulate objects whose .encode() raises to hit the except branches."""
    class BadStr:
        def __init__(self, s):
            self.s = s
        def __str__(self):
            return self.s
        def encode(self, *a, **k):
            raise Exception("encode-failure")

    bad = BadStr("SecurePass123!")

    # Hashing should succeed even if .encode raises, because code falls back to str(...).encode(...)
    hashed = jwt_module.get_password_hash(bad)
    assert isinstance(hashed, str) and len(hashed) > 0

    # Verify should also succeed using the fallback path
    ok = jwt_module.verify_password(bad, hashed)
    assert ok is True


def test_password_truncation_long_passwords():
    """Ensure truncation branch triggers for passwords longer than 72 bytes."""
    long_pw = "p" * 200  # definitely >72 bytes
    hashed = jwt_module.get_password_hash(long_pw)
    assert isinstance(hashed, str) and len(hashed) > 0

    # Verify using the original long password should still succeed because
    # the implementation truncates to the first 72 bytes consistently.
    assert jwt_module.verify_password(long_pw, hashed) is True
