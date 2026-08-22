import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.exceptions import UserAlreadyExistsException
from app.models.user import User
from app.schemas.user import UserCreate


class UserRepository:
    def get_by_id(self, db: Session, user_id: uuid.UUID) -> Optional[User]:
        return db.scalar(select(User).where(User.id == user_id))

    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.scalar(select(User).where(User.username == username))

    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.scalar(select(User).where(User.email == email))

    def create(self, db: Session, user_in: UserCreate, password_hash: str = "temp_placeholder_hash") -> User:
        db_user = User(
            username=user_in.username,
            email=user_in.email,
            password_hash=password_hash
        )
        db.add(db_user)
        try:
            db.commit()
            db.refresh(db_user)
            return db_user
        except IntegrityError as err:
            db.rollback()
            raise UserAlreadyExistsException("User with this username or email already exists.") from err
