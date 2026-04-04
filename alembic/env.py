import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# ── Import Base and ALL models so autogenerate can detect schema changes ──────
# Models are imported here so their metadata registers against Base.metadata.
# Add new model imports here as each phase introduces new tables.
from app.core.database import Base, DATABASE_URL  # noqa: F401 — registers Base.metadata

# Phase 1 models
from app.auth.auth_models import CaFirm       # noqa: F401
from app.clients.clients_models import Client

# Phase 2 models (uncomment in Day 2.2 / 2.3):
# from app.modules.uploads.models import UploadJob              # noqa: F401
# from app.modules.reconciliation.models import InvoiceLedger  # noqa: F401

# Phase 3 models (uncomment in Day 3.1):
# from app.modules.reconciliation.models import ReconciliationLog  # noqa: F401

# ─────────────────────────────────────────────────────────────────────────────

# Alembic Config object — gives access to .ini values
config = context.config

# Set up Python logging from alembic.ini [loggers] section
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Inject DATABASE_URL constructed in database.py (from individual .env components)
# ConfigParser treats '%' as interpolation — escape it with '%%'
config.set_main_option("sqlalchemy.url", DATABASE_URL.replace("%", "%%"))

# Target metadata for --autogenerate support
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode — emit SQL to stdout without a live DB connection.
    Useful for generating migration scripts to review before applying.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    Run migrations using an async engine.
    NullPool is used so that Alembic does not hold a connection open between steps.
    """
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
