"""Model data kategori."""

from sqlalchemy import Column, Integer, Text
from sqlalchemy.orm import relationship

from pyramid_katalog.models.meta import Base


class Category(Base):
    """Tabel kategori yang menaungi banyak produk.

    Atribut:
        id (int): primary key autoincrement.
        nama (str): nama kategori, unik.
        deskripsi (str): keterangan singkat, boleh kosong.
        products (list): daftar produk pada kategori ini (one-to-many).
    """

    __tablename__ = "category"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nama = Column(Text, nullable=False, unique=True)
    deskripsi = Column(Text, nullable=True)

    products = relationship("Product", back_populates="category")

    def __repr__(self):
        return f"<Category {self.id} - {self.nama}>"
