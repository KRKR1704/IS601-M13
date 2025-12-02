# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
from datetime import datetime
from uuid import UUID
from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from app.schemas.user import UserResponse
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")


def _extract_token_from_request(request: Request) -> Optional[str]:
    """Attempt to extract a bearer token from the Authorization header or an access_token cookie."""
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        return auth_header.split(" ", 1)[1].strip()

    # Fallback to cookie named `access_token`
    cookie_token = request.cookies.get("access_token")
    if cookie_token:
        # Accept either raw token or "Bearer <token>"
        if cookie_token.lower().startswith("bearer "):
            return cookie_token.split(" ", 1)[1].strip()
        return cookie_token.strip()

    return None


def get_current_user(request: Request = None, token: Optional[str] = None) -> UserResponse:
    if token:
        pass
    elif isinstance(request, str):
        token = request
    else:
        token = _extract_token_from_request(request) if request is not None else None
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = User.verify_token(token)
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        if isinstance(token_data, dict):
            if "username" in token_data:
                return UserResponse(**token_data)
            elif "sub" in token_data:
                return UserResponse(
                    id=token_data["sub"],
                    username="unknown",
                    email="unknown@example.com",
                    first_name="Unknown",
                    last_name="User",
                    is_active=True,
                    is_verified=False,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )

        elif isinstance(token_data, UUID):
            return UserResponse(
                id=token_data,
                username="unknown",
                email="unknown@example.com",
                first_name="Unknown",
                last_name="User",
                is_active=True,
                is_verified=False,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_active_user(current_user: UserResponse = Depends(get_current_user)) -> UserResponse:
    """Ensure that the current user is active."""
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user
