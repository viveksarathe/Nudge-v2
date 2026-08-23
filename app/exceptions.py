class AppBaseException(Exception):
    """Base exception class for all application errors."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class UserAlreadyExistsException(AppBaseException):
    """Raised when a user with the given username or email already exists."""
    pass


class UserNotFoundException(AppBaseException):
    """Raised when a requested user is not found."""
    pass


class InvalidCredentialsException(AppBaseException):
    """Raised when login credentials (email or password) are incorrect."""
    pass


class InvalidTokenException(AppBaseException):
    """Raised when a JWT is missing, malformed, or expired."""
    pass
