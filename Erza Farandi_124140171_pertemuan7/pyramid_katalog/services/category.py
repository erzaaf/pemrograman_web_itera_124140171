"""Logika bisnis untuk data kategori."""

from sqlalchemy import func, select

from pyramid_katalog.models.category import Category
from pyramid_katalog.models.product import Product
from pyramid_katalog.services import ConflictError, NotFoundError


def list_categories(session):
    """Ambil seluruh kategori, diurutkan berdasarkan id.

    Args:
        session (Session): session database.

    Returns:
        list[Category]: daftar kategori.
    """
    return session.scalars(select(Category).order_by(Category.id)).all()


def get_category(session, category_id):
    """Ambil satu kategori berdasarkan id.

    Args:
        session (Session): session database.
        category_id (int): id kategori.

    Raises:
        NotFoundError: jika kategori tidak ditemukan.

    Returns:
        Category: kategori yang dicari.
    """
    category = session.get(Category, category_id)
    if category is None:
        raise NotFoundError(
            f"Kategori dengan id {category_id} tidak ditemukan")
    return category


def create_category(session, data):
    """Buat kategori baru.

    Args:
        session (Session): session database.
        data (dict): data kategori yang sudah divalidasi.

    Raises:
        ConflictError: jika nama kategori sudah dipakai.

    Returns:
        Category: kategori yang baru dibuat.
    """
    _pastikan_nama_unik(session, data["nama"])

    category = Category(**data)
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


def update_category(session, category_id, data):
    """Perbarui kategori yang sudah ada.

    Args:
        session (Session): session database.
        category_id (int): id kategori.
        data (dict): field yang ingin diubah.

    Raises:
        NotFoundError: jika kategori tidak ditemukan.
        ConflictError: jika nama baru sudah dipakai kategori lain.

    Returns:
        Category: kategori setelah diperbarui.
    """
    category = get_category(session, category_id)

    if "nama" in data:
        _pastikan_nama_unik(session, data["nama"], kecuali_id=category_id)

    for field, value in data.items():
        setattr(category, field, value)

    session.commit()
    session.refresh(category)
    return category


def delete_category(session, category_id):
    """Hapus kategori bila belum dipakai produk.

    Args:
        session (Session): session database.
        category_id (int): id kategori.

    Raises:
        NotFoundError: jika kategori tidak ditemukan.
        ConflictError: jika kategori masih memiliki produk.

    Returns:
        dict: data kategori yang sudah dihapus.
    """
    category = get_category(session, category_id)

    jumlah_produk = session.scalar(
        select(func.count())
        .select_from(Product)
        .where(Product.category_id == category_id)
    )
    if jumlah_produk:
        raise ConflictError(
            f"Kategori masih dipakai {jumlah_produk} produk, "
            "hapus produknya lebih dulu")

    data = {
        "id": category.id,
        "nama": category.nama,
        "deskripsi": category.deskripsi,
    }
    session.delete(category)
    session.commit()
    return data


def _pastikan_nama_unik(session, nama, kecuali_id=None):
    """Pastikan nama kategori belum dipakai (tanpa beda huruf besar/kecil).

    Args:
        session (Session): session database.
        nama (str): nama kategori yang akan dipakai.
        kecuali_id (int | None): id yang diabaikan saat update.

    Raises:
        ConflictError: jika nama sudah dipakai.
    """
    query = select(Category).where(
        func.lower(Category.nama) == nama.strip().lower())
    if kecuali_id is not None:
        query = query.where(Category.id != kecuali_id)

    if session.scalars(query).first() is not None:
        raise ConflictError(f"Kategori dengan nama '{nama}' sudah ada")
