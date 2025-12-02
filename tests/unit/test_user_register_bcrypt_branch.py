# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
import uuid
import pytest
from app.models.user import User
from app.core import config as app_config


def test_bcrypt_long_password_rejection(db_session, monkeypatch):
    monkeypatch.setattr(app_config.settings, "HASH_SCHEME", "bcrypt", raising=False)
    import app.models.user as app_user_mod
    monkeypatch.setattr(app_user_mod.settings, "HASH_SCHEME", "bcrypt", raising=False)

    long_pw = "x" * 300
    data = {
        "first_name": "Bcrypt",
        "last_name": "Branch",
        "email": f"bcrypt{uuid.uuid4()}@example.com",
        "username": f"bcryptuser_{uuid.uuid4().hex[:8]}",
        "password": long_pw,
    }

    with pytest.raises(ValueError) as exc:
        User.register(db_session, data)
    assert "Password is too long" in str(exc.value)
