# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
from typing import Any
import uuid
import pytest

from app.models.user import User

class BadEncode:
    def __init__(self, s: Any):
        self.s = s
    def __str__(self):
        return str(self.s)
    def __len__(self):
        return len(str(self.s))
    # emulate a problematic encode implementation
    def encode(self, *a, **k):
        raise Exception("encode-failure")


def test_register_with_object_having_bad_encode(db_session):
    """Ensure User.register handles password objects whose .encode() raises."""
    pwd_obj = BadEncode("SecurePass123!")
    data = {
        "first_name": "Edge",
        "last_name": "Case",
        "email": f"edge{uuid.uuid4()}@example.com",
        "username": f"edgeuser_{uuid.uuid4().hex[:8]}",
        "password": pwd_obj,
    }

    # Should not raise and should add the user to the session
    user = User.register(db_session, data)
    assert user.username.startswith("edgeuser_")


def test_register_rejects_long_password(db_session):
    """Passwords longer than bcrypt limit are rejected when using bcrypt;
    when using Argon2 they are accepted."""
    from app.core.config import settings
    long_pw = "p" * 200
    data = {
        "first_name": "Long",
        "last_name": "Password",
        "email": f"long{uuid.uuid4()}@example.com",
        "username": f"longuser_{uuid.uuid4().hex[:8]}",
        "password": long_pw,
    }
    if getattr(settings, "HASH_SCHEME", "bcrypt") == "bcrypt":
        with pytest.raises(ValueError) as exc:
            User.register(db_session, data)
        assert "Password is too long" in str(exc.value)
    else:
        user = User.register(db_session, data)
        assert user.username.startswith("longuser_")
