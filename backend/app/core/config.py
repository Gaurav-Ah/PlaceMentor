import os
import secrets
from functools import lru_cache
from dotenv import load_dotenv

load_dotenv()

_DEV_JWT_SECRET = secrets.token_urlsafe(48)


class Settings:
    PROJECT_NAME: str = "PlaceMentor API"
    VERSION: str = "1.0.0"
    ENV: str = os.getenv("ENV", "development")
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    @property
    def database_url(self) -> str:
        raw_url = os.getenv("DATABASE_URL", "").strip()
        if not raw_url:
            return "sqlite:///./placementor.db"
        if raw_url.startswith("postgres://"):
            raw_url = raw_url.replace("postgres://", "postgresql+psycopg://", 1)
        elif raw_url.startswith("postgresql://") and "+psycopg" not in raw_url:
            raw_url = raw_url.replace("postgresql://", "postgresql+psycopg://", 1)
        return raw_url

    @property
    def jwt_secret(self) -> str:
        secret = os.getenv("JWT_SECRET", "").strip()
        if secret:
            return secret
        if self.ENV == "production":
            raise RuntimeError("JWT_SECRET environment variable is required in production.")
        return _DEV_JWT_SECRET

    @property
    def allowed_origins(self) -> list[str]:
        origins = [o.strip() for o in self.FRONTEND_URL.split(",") if o.strip()]
        if self.ENV != "production":
            for dev_origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
                if dev_origin not in origins:
                    origins.append(dev_origin)
        return origins


@lru_cache
def get_settings() -> Settings:
    return Settings()
