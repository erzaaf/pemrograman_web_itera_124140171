"""Konfigurasi environment Alembic untuk aplikasi Pyramid."""

import os
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from dotenv import load_dotenv
from pyramid.paster import get_appsettings
from sqlalchemy import engine_from_config, pool

from pyramid_katalog import models  # noqa: F401 (daftarkan semua model)
from pyramid_katalog.models.meta import Base

load_dotenv()

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

# URL database: DATABASE_URL (.env) lebih diutamakan, lalu sqlalchemy.url
# dari berkas .ini (dipilih lewat PYRAMID_CONFIG atau opsi -c Alembic).
config_uri = (os.environ.get("PYRAMID_CONFIG")
              or config.config_file_name
              or "development.ini")
if not os.path.isabs(config_uri):
    root_proyek = Path(__file__).resolve().parents[2]
    config_uri = str(root_proyek / config_uri)

settings = get_appsettings(config_uri)
database_url = os.environ.get("DATABASE_URL") or settings["sqlalchemy.url"]
config.set_main_option("sqlalchemy.url", database_url)

target_metadata = Base.metadata


def run_migrations_offline():
    """Jalankan migrasi dalam mode offline (hanya menghasilkan SQL)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Jalankan migrasi dengan koneksi database sungguhan."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
