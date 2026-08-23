import uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

import jwt

from app.core.security import decode_access_token
from app.db.database import get_db
from app.exceptions import InvalidTokenException, UserNotFoundException
from app.models.user import User
from app.repositories.user import UserRepository

# HTTPBearer reads "Authorization: Bearer <token>" from the request header
bearer_scheme = HTTPBearer()
user_repo = UserRepository()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    FastAPI dependency that:
      1. Extracts the Bearer token from the Authorization header.
      2. Decodes and validates the JWT.
      3. Looks up the user in the database.
      4. Returns the authenticated User model instance.

    Raises 401 if the token is missing, malformed, expired, or the user no longer exists.
    """
    token = credentials.credentials
    try:
        user_id: uuid.UUID = decode_access_token(token)
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = user_repo.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user
