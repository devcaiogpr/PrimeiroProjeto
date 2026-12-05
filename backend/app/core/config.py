from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

# backend/app/core/config.py -> parents[2] = backend/
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    app_name: str = "CRUD Usuarios"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    database_url: str = f"sqlite:///{(BASE_DIR / 'app.db').as_posix()}"

    @field_validator("database_url")
    @classmethod
    def resolver_sqlite_relativo(cls, value: str) -> str:
        """Caminho SQLite relativo é resolvido a partir de backend/, não do diretório atual."""
        url = make_url(value)
        if url.get_backend_name() != "sqlite":
            return value
        database = url.database
        if not database or database == ":memory:" or Path(database).is_absolute():
            return value
        absoluto = (BASE_DIR / database).resolve().as_posix()
        return url.set(database=absoluto).render_as_string(hide_password=False)


settings = Settings()
