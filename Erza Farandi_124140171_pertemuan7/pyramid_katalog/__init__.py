"""Konfigurasi utama aplikasi Pyramid RESTful API Katalog."""

import os

from dotenv import load_dotenv
from pyramid.config import Configurator
from sqlalchemy import engine_from_config, pool
from sqlalchemy.orm import sessionmaker


def main(global_config, **settings):
    """Bangun dan kembalikan aplikasi WSGI Pyramid.

    Args:
        global_config (dict): konfigurasi global dari PasteDeploy.
        **settings: pengaturan dari berkas .ini (termasuk sqlalchemy.url).

    Returns:
        WSGIApplication: aplikasi Pyramid yang siap dijalankan pserve.
    """
    load_dotenv()

    # DATABASE_URL pada .env diprioritaskan agar kredensial tidak
    # ditulis langsung di berkas .ini.
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        settings["sqlalchemy.url"] = database_url

    config = Configurator(settings=settings)

    engine = engine_from_config(
        settings, "sqlalchemy.", poolclass=pool.NullPool)
    config.registry.dbmaker = sessionmaker(bind=engine)

    def get_dbsession(request):
        """Buat session database baru untuk satu request."""
        return request.registry.dbmaker()

    config.add_request_method(get_dbsession, "dbsession", reify=True)

    config.include("pyramid_katalog.routes")
    config.scan("pyramid_katalog.views")
    return config.make_wsgi_app()
