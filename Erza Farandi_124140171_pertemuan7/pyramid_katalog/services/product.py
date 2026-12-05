"""Logika bisnis untuk data produk."""

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from pyramid_katalog.models.category import Category
from pyramid_katalog.models.product import Product
from pyramid_katalog.services import ConflictError, NotFoundError


def list_products(session):
    """Ambil seluruh produk beserta kategorinya.

    Args:
        session (Session): session database.

    Returns:
        list[Product]: daftar produk.
    """
    query = (
        select(Product)
        .options(joinedload(Product.category))
        .order_by(Product.id)
    )
    return session.scalars(query).all()


def get_product(session, product_id):
    """Ambil satu produk berdasarkan id.

    Args:
        session (Session): session database.
        product_id (int): id produk.

    Raises:
        NotFoundError: jika produk tidak ditemukan.

    Returns:
        Product: produk yang dicari.
    """
    product = session.get(Product, product_id)
    if product is None:
        raise NotFoundError(
            f"Produk dengan id {product_id} tidak ditemukan")
    return product


def create_product(session, data):
    """Buat produk baru pada kategori yang ada.

    Args:
        session (Session): session database.
        data (dict): data produk yang sudah divalidasi.

    Raises:
        ConflictError: jika category_id tidak ditemukan.

    Returns:
        Product: produk yang baru dibuat.
    """
    _pastikan_kategori_ada(session, data["category_id"])

    product = Product(**data)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


def update_product(session, product_id, data):
    """Perbarui produk yang sudah ada.

    Args:
        session (Session): session database.
        product_id (int): id produk.
        data (dict): field yang ingin diubah.

    Raises:
        NotFoundError: jika produk tidak ditemukan.
        ConflictError: jika category_id baru tidak ditemukan.

    Returns:
        Product: produk setelah diperbarui.
    """
    product = get_product(session, product_id)

    if "category_id" in data:
        _pastikan_kategori_ada(session, data["category_id"])

    for field, value in data.items():
        setattr(product, field, value)

    session.commit()
    session.refresh(product)
    return product


def delete_product(session, product_id):
    """Hapus satu produk.

    Args:
        session (Session): session database.
        product_id (int): id produk.

    Raises:
        NotFoundError: jika produk tidak ditemukan.

    Returns:
        dict: data produk yang sudah dihapus.
    """
    product = get_product(session, product_id)

    data = {
        "id": product.id,
        "nama": product.nama,
        "harga": product.harga,
        "stok": product.stok,
        "category_id": product.category_id,
    }
    session.delete(product)
    session.commit()
    return data


def _pastikan_kategori_ada(session, category_id):
    """Pastikan kategori yang dirujuk benar-benar ada.

    Args:
        session (Session): session database.
        category_id (int): id kategori yang dirujuk.

    Raises:
        ConflictError: jika kategori tidak ditemukan.
    """
    if session.get(Category, category_id) is None:
        raise ConflictError(
            f"Kategori dengan id {category_id} tidak ditemukan")
