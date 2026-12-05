"""Migrasi database dan pengisian data awal aplikasi katalog.

Cukup satu perintah:

    python -m pyramid_katalog.scripts.initialize_db development.ini

atau lewat entry point setelah ``pip install -e .``:

    initialize_db development.ini
"""

import logging
import os
import sys
from pathlib import Path

from alembic import command
from alembic.config import Config as AlembicConfig
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config, func, pool, select
from sqlalchemy.orm import sessionmaker

from pyramid_katalog.models.category import Category
from pyramid_katalog.models.product import Product

DATA_KATEGORI = [
    {"nama": "Elektronik", "deskripsi": "Perangkat elektronik dan gadget"},
    {"nama": "Pakaian", "deskripsi": "Pakaian pria dan wanita"},
    {"nama": "Makanan", "deskripsi": "Makanan dan minuman kemasan"},
]

DATA_PRODUK = [
    {"nama": "Laptop ASUS VivoBook", "harga": 8500000, "stok": 12,
     "kategori": "Elektronik"},
    {"nama": "Smartphone Samsung Galaxy", "harga": 4500000, "stok": 20,
     "kategori": "Elektronik"},
    {"nama": "Kaos Polos Cotton Combed", "harga": 85000, "stok": 50,
     "kategori": "Pakaian"},
    {"nama": "Kopi Arabika Gayo 250g", "harga": 65000, "stok": 35,
     "kategori": "Makanan"},
]


def jalankan_migrasi(config_uri):
    """Terapkan seluruh migrasi Alembic ke database.

    Lokasi folder migrasi ditentukan langsung dari kode, sehingga tidak
    memerlukan berkas alembic.ini terpisah.

    Args:
        config_uri (str): berkas .ini yang dipakai (mis. development.ini).
    """
    folder_alembic = Path(__file__).resolve().parents[1] / "alembic"
    os.environ["PYRAMID_CONFIG"] = config_uri

    alembic_cfg = AlembicConfig()
    alembic_cfg.set_main_option("script_location", str(folder_alembic))

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)-5.5s [%(name)s] %(message)s",
    )

    print("Menerapkan migrasi Alembic...", flush=True)
    command.upgrade(alembic_cfg, "head")
    print(flush=True)


def isi_data_awal(session):
    """Isi tabel kategori dan produk dengan data awal.

    Args:
        session (Session): session database.

    Returns:
        int: jumlah baris baru yang ditambahkan.
    """
    print("Mengisi data awal ke database...", flush=True)
    jumlah_baru = 0
    kategori = {}

    for data in DATA_KATEGORI:
        category = session.scalars(
            select(Category).where(Category.nama == data["nama"])
        ).first()
        if category is None:
            category = Category(**data)
            session.add(category)
            session.flush()
            print(f"  + kategori {data['nama']}")
            jumlah_baru += 1
        else:
            print(f"  = kategori {data['nama']} sudah ada, dilewati")
        kategori[data["nama"]] = category

    for data in DATA_PRODUK:
        product = session.scalars(
            select(Product).where(Product.nama == data["nama"])
        ).first()
        if product is not None:
            print(f"  = produk {data['nama']} sudah ada, dilewati")
            continue

        session.add(Product(
            nama=data["nama"],
            harga=data["harga"],
            stok=data["stok"],
            category_id=kategori[data["kategori"]].id,
        ))
        print(f"  + produk {data['nama']} ({data['kategori']})")
        jumlah_baru += 1

    session.commit()
    return jumlah_baru


def main(argv=sys.argv):
    """Baca konfigurasi, terapkan migrasi, lalu isi data awal.

    Args:
        argv (list): argumen baris perintah; elemen kedua adalah berkas
            .ini (contoh: development.ini).

    Returns:
        None
    """
    if len(argv) < 2:
        print("Penggunaan: initialize_db development.ini")
        sys.exit(1)

    config_uri = argv[1]
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)

    jalankan_migrasi(config_uri)

    engine = engine_from_config(
        settings, "sqlalchemy.", poolclass=pool.NullPool)
    session = sessionmaker(bind=engine)()

    jumlah_baru = isi_data_awal(session)

    total_kategori = session.scalar(
        select(func.count()).select_from(Category))
    total_produk = session.scalar(
        select(func.count()).select_from(Product))
    session.close()

    print()
    print(f"Seeding selesai: {jumlah_baru} data baru ditambahkan.")
    print(f"Total di database: {total_kategori} kategori, "
          f"{total_produk} produk.")


if __name__ == "__main__":
    main()
