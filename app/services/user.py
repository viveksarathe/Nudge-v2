import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password, verify_password, create_access_token
from app.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    InvalidCredentialsException,
)
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse


class UserService:
    def __init__(self, user_repo: UserRepository | None = None):
        self.user_repo = user_repo or UserRepository()

    # ── Registration ──────────────────────────────────────────────────────────

    def create_user(self, db: Session, user_in: UserCreate) -> UserResponse:
        # 1. Application-level validation (friendly errors before hitting the DB)
        if self.user_repo.get_by_username(db, user_in.username):
            raise UserAlreadyExistsException("Username is already taken")

        if self.user_repo.get_by_email(db, user_in.email):
            raise UserAlreadyExistsException("Email is already registered")

        # 2. Hash the password before it touches the database
        password_hash = hash_password(user_in.password)

        # 3. Service owns the transaction boundary
        try:
            user = self.user_repo.create(db, user_in, password_hash)
            db.commit()
            return user
        except IntegrityError as err:
            # Race condition: another request inserted the same username/email
            # between our check above and our INSERT.
            # PostgreSQL's UNIQUE constraint is the final guarantee.
            db.rollback()
            raise UserAlreadyExistsException("User with this username or email already exists.") from err
        except Exception:
            db.rollback()
            raise

    # ── Login ─────────────────────────────────────────────────────────────────

    def login(self, db: Session, credentials: UserLogin) -> TokenResponse:
        # 1. Look up user by email
        user = self.user_repo.get_by_email(db, credentials.email)

        # 2. Always verify — don't short-circuit on "user not found"
        #    to avoid leaking which emails are registered.
        if user is None or not verify_password(credentials.password, user.password_hash):
            raise InvalidCredentialsException("Invalid email or password")

        # 3. Create a JWT containing only the user's UUID
        token = create_access_token(user.id)
        return TokenResponse(access_token=token)

    # ── Lookup ────────────────────────────────────────────────────────────────

    def get_user_by_id(self, db: Session, user_id: uuid.UUID) -> UserResponse:
        user = self.user_repo.get_by_id(db, user_id)
        if not user:
            raise UserNotFoundException(f"User with ID '{user_id}' not found")
        return user
