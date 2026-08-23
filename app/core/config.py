import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

    def validate(self):
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL is required")
        if not self.JWT_SECRET:
            raise ValueError("JWT_SECRET is required")


settings = Settings()
settings.validate()
