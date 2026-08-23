import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.exceptions import UserAlreadyExistsException, UserNotFoundException
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserResponse


class UserService:
    def __init__(self, user_repo: UserRepository | None = None):
        self.user_repo = user_repo or UserRepository()

    def create_user(self, db: Session, user_in: UserCreate) -> UserResponse:
        # 1. Application-level validation
        if self.user_repo.get_by_username(db, user_in.username):
            raise UserAlreadyExistsException("Username is already taken")

        if self.user_repo.get_by_email(db, user_in.email):
            raise UserAlreadyExistsException("Email is already registered")

        # 2. Service owns the business transaction (commit on success, rollback on failure)
        try:
            user = self.user_repo.create(db, user_in)
            db.commit()
            return user
        except IntegrityError as err:
            db.rollback()
            raise UserAlreadyExistsException("User with this username or email already exists.") from err
        except Exception:
            db.rollback()
            raise

    def get_user_by_id(self, db: Session, user_id: uuid.UUID) -> UserResponse:
        user = self.user_repo.get_by_id(db, user_id)
        if not user:
            raise UserNotFoundException(f"User with ID '{user_id}' not found")
        return user
