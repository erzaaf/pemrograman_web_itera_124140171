"""Konfigurasi paket aplikasi Pyramid Katalog."""

from setuptools import find_packages, setup

setup(
    name="pyramid_katalog",
    version="1.0",
    description="RESTful API katalog produk dengan relasi kategori",
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    install_requires=[
        "pyramid>=2.0",
        "SQLAlchemy>=2.0",
        "alembic>=1.13",
        "marshmallow>=3.20",
        "python-dotenv>=1.0",
        "waitress",
        "psycopg[binary]>=3.1",
    ],
    extras_require={
        "testing": ["pytest", "webtest"],
    },
    entry_points={
        "paste.app_factory": [
            "main = pyramid_katalog:main",
        ],
        "console_scripts": [
            "initialize_db = pyramid_katalog.scripts.initialize_db:main",
        ],
    },
)
