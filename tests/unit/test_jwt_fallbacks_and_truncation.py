# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
import pytest
from passlib.context import CryptContext

from app.auth import jwt as jwt_module


def test_verify_fallback_when_pwd_context_raises(monkeypatch):
    pw = "SecurePass123!"
    class FakeFallback:
        def __init__(self, *a, **k):
            pass
        def verify(self, plain, hashed):
            return True
    monkeypatch.setattr(jwt_module.pwd_context, "verify", lambda *_a, **_k: (_ for _ in ()).throw(Exception("boom")))
    monkeypatch.setattr(jwt_module, "CryptContext", FakeFallback)

    assert jwt_module.verify_password(pw, "$2b$fakehash") is True


def test_get_password_hash_truncates_when_using_bcrypt(monkeypatch):
    long_pw = "p" * 200
    orig = jwt_module.settings.HASH_SCHEME
    jwt_module.settings.HASH_SCHEME = "bcrypt"
    try:
        hashed = jwt_module.get_password_hash(long_pw)
        assert isinstance(hashed, str) and len(hashed) > 0
        assert jwt_module.verify_password(long_pw, hashed) is True
    finally:
        jwt_module.settings.HASH_SCHEME = orig


def test_get_password_hash_fallbacks_to_bcrypt_when_hash_throws(monkeypatch):
    pw = "SecurePass123!"
    monkeypatch.setattr(jwt_module.pwd_context, "hash", lambda *_a, **_k: (_ for _ in ()).throw(Exception("hash-failure")))
    monkeypatch.setattr(jwt_module.pwd_context, "verify", lambda *_a, **_k: (_ for _ in ()).throw(Exception("verify-failure")))
    class FakeFallbackCtx:
        def __init__(self, *a, **k):
            pass
        def hash(self, pw):
            return "$2b$fakehash"
        def verify(self, plain, hashed):
            return True

    monkeypatch.setattr(jwt_module, "CryptContext", FakeFallbackCtx)

    hashed = jwt_module.get_password_hash(pw)
    assert jwt_module.verify_password(pw, hashed) is True
