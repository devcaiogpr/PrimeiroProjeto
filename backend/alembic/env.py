from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection, create_engine, pool

import app.models  # noqa: F401  (registra os models no Base.metadata)
from app.core.config import settings
from app.db.session import Base

config = context.config

# Conexão injetada (usada pelos testes, banco em memória). Sem ela, usa settings.database_url.
conexao_injetada: Connection | None = config.attributes.get("connection")

# Só configura logging pelo .ini quando rodando via CLI (não mexe no logging do pytest).
if config.config_file_name is not None and conexao_injetada is None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Modo offline: gera SQL sem conectar ao banco."""
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def _executar(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Modo online: conecta ao banco e aplica as migrations."""
    if conexao_injetada is not None:
        _executar(conexao_injetada)
        return

    engine = create_engine(settings.database_url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        _executar(connection)


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
