from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import BASE_DIR
from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def db_session() -> Iterator[Session]:
    """Sessão num SQLite em memória, novo a cada teste, com schema criado pelas migrations."""
    # StaticPool: todas as conexões reaproveitam a mesma, senão cada uma veria um banco vazio.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    cfg = Config(str(BASE_DIR / "alembic.ini"))
    with engine.begin() as connection:
        cfg.attributes["connection"] = connection
        command.upgrade(cfg, "head")

    session = Session(bind=engine, autoflush=False)
    try:
        yield session
    finally:
        session.close()
        engine.dispose()
