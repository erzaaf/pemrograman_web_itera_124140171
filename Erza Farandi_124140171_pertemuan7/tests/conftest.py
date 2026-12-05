"""Fixture pytest untuk menguji endpoint API."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from pyramid.paster import get_appsettings
from webtest import TestApp

from pyramid_katalog import main

ROOT = Path(__file__).resolve().parents[1]
FOLDER_ALEMBIC = ROOT / "pyramid_katalog" / "alembic"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    """Buat aplikasi uji dengan database SQLite sementara.

    Args:
        tmp_path (Path): folder sementara dari pytest.
        monkeypatch (MonkeyPatch): fixture untuk mengganti environment.

    Returns:
        TestApp: aplikasi siap diuji lewat request HTTP.
    """
    database_url = f"sqlite:///{(tmp_path / 'test.sqlite').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", database_url)

    alembic_cfg = Config()
    alembic_cfg.set_main_option("script_location", str(FOLDER_ALEMBIC))
    command.upgrade(alembic_cfg, "head")

    settings = get_appsettings(str(ROOT / "development.ini"))
    settings["sqlalchemy.url"] = database_url
    return TestApp(main({}, **settings))
