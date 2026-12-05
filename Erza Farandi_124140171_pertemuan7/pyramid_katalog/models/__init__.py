"""Registrasi seluruh model agar terdeteksi Alembic dan aplikasi."""

from pyramid_katalog.models.category import Category
from pyramid_katalog.models.meta import Base
from pyramid_katalog.models.product import Product

__all__ = ["Base", "Category", "Product"]
