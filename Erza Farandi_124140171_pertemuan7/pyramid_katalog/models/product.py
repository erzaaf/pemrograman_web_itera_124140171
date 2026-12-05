"""Model data produk."""

from sqlalchemy import Column, ForeignKey, Integer, Text
from sqlalchemy.orm import relationship

from pyramid_katalog.models.meta import Base


class Product(Base):
    """Tabel produk yang dimiliki satu kategori.

    Atribut:
        id (int): primary key autoincrement.
        nama (str): nama produk.
        harga (int): harga dalam rupiah, harus lebih dari 0.
        stok (int): jumlah stok, tidak boleh negatif.
        category_id (int): foreign key ke tabel category.
        category (Category): objek kategori pemilik produk (many-to-one).
    """

    __tablename__ = "product"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nama = Column(Text, nullable=False)
    harga = Column(Integer, nullable=False)
    stok = Column(Integer, nullable=False, default=0)
    category_id = Column(
        Integer, ForeignKey("category.id"), nullable=False, index=True)

    category = relationship("Category", back_populates="products")

    def __repr__(self):
        return f"<Product {self.id} - {self.nama}>"
