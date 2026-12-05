# RESTful API Katalog Produk — Pyramid

**Erza Farandi** · NIM **124140171** · Kelas Praktikum **RB**

Backend REST API untuk katalog produk dengan dua entitas yang berelasi.
Aplikasi dibangun dengan Pyramid, SQLAlchemy, Marshmallow, Alembic, dan
diuji memakai pytest.

## Relasi dua model

```
Category 1 ──── N Product
```

- `Category` (tabel `category`): `id`, `nama` (unik), `deskripsi`.
- `Product` (tabel `product`): `id`, `nama`, `harga`, `stok`,
  `category_id` (foreign key ke `category.id`).

Satu kategori memiliki banyak produk, sedangkan satu produk hanya dimiliki
satu kategori. Relasi didefinisikan dengan `ForeignKey` dan
`relationship(back_populates=...)`:

```python
# models/category.py
products = relationship("Product", back_populates="category")

# models/product.py
category_id = Column(Integer, ForeignKey("category.id"), nullable=False)
category = relationship("Category", back_populates="products")
```

Kategori yang masih memiliki produk tidak boleh dihapus (respons `400`).
Aturan ini ada di service layer, bukan di view.

## Fitur

- CRUD penuh untuk kategori dan produk (Create, Read All, Read Detail,
  Update, Delete).
- Validasi data masukan dan keluaran memakai **Marshmallow**
  (`schemas/category.py`, `schemas/product.py`).
- **Service layer** memisahkan logika bisnis dari view
  (`services/category.py`, `services/product.py`).
- Migrasi database dengan **Alembic** (dua revisi: tabel kategori lalu
  tabel produk).
- **Unit test pytest** untuk endpoint kategori dan produk.

## Struktur folder

```
Erza Farandi_124140171_pertemuan7/
├── development.ini
├── production.ini
├── setup.py
├── README.md
├── .gitignore
├── .env                        (lokal, tidak diunggah)
├── pyramid_katalog/
│   ├── __init__.py
│   ├── routes.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       ├── 20261129_create_category_table.py
│   │       └── 20261129_create_product_table.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── meta.py
│   │   ├── category.py
│   │   └── product.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── category.py
│   │   └── product.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── category.py
│   │   └── product.py
│   ├── scripts/
│   │   ├── __init__.py
│   │   └── initialize_db.py
│   └── views/
│       ├── __init__.py
│       ├── default.py
│       ├── category.py
│       └── product.py
└── tests/
    ├── conftest.py
    ├── test_category.py
    └── test_product.py
```

## Instalasi

```bash
python -m venv venv
venv\Scripts\activate
pip install -e ".[testing]"
```

Pada Linux/macOS, aktifkan environment dengan
`source venv/bin/activate`.

## Konfigurasi .env

Buat berkas `.env` di folder ini (berkas ini sudah masuk `.gitignore`):

```env
DATABASE_URL=sqlite:///pyramid_katalog.sqlite
```

Untuk PostgreSQL, gunakan URL lengkap:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/pyramid_katalog
```

`DATABASE_URL` dibaca oleh `pyramid_katalog/__init__.py` dan
`pyramid_katalog/alembic/env.py`. Bila `.env` tidak ada, aplikasi memakai
`sqlalchemy.url` dari `development.ini`.

## Migrasi database dan data awal

```bash
python -m pyramid_katalog.scripts.initialize_db development.ini
```

Perintah ini menjalankan migrasi Alembic (`upgrade head`) lalu mengisi data
awal: 3 kategori dan 4 produk. Aman diulang karena data yang sudah ada
dilewati.

Migrasi yang dijalankan:

1. `20261129_create_category_table.py` — membuat tabel `category`.
2. `20261129_create_product_table.py` — membuat tabel `product` beserta
   foreign key ke `category`.

## Menjalankan server

```bash
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`.

## Endpoint API

| Method | URL | Keterangan |
|---|---|---|
| GET | `/api/category` | Daftar seluruh kategori |
| GET | `/api/category/{id}` | Detail kategori (404 jika tidak ada) |
| POST | `/api/category` | Tambah kategori (400 jika tidak valid) |
| PUT | `/api/category/{id}` | Perbarui kategori |
| DELETE | `/api/category/{id}` | Hapus kategori (400 jika masih dipakai produk) |
| GET | `/api/product` | Daftar seluruh produk + kategorinya |
| GET | `/api/product/{id}` | Detail produk (404 jika tidak ada) |
| POST | `/api/product` | Tambah produk (400 jika tidak valid) |
| PUT | `/api/product/{id}` | Perbarui produk |
| DELETE | `/api/product/{id}` | Hapus produk |

Field wajib kategori: `nama`. Field wajib produk: `nama`, `harga`,
`category_id`; `stok` opsional dengan nilai bawaan `0`.

## Contoh pengujian dengan cURL

Di PowerShell gunakan `curl.exe` (bukan `curl`).

```bash
curl.exe -i http://localhost:6543/api/category
```

```bash
curl.exe -i -X POST http://localhost:6543/api/category \
  -H "Content-Type: application/json" \
  -d "{\"nama\":\"Olahraga\",\"deskripsi\":\"Alat olahraga\"}"
```

```bash
curl.exe -i -X POST http://localhost:6543/api/product \
  -H "Content-Type: application/json" \
  -d "{\"nama\":\"Matras Yoga\",\"harga\":150000,\"stok\":10,\"category_id\":4}"
```

```bash
curl.exe -i -X PUT http://localhost:6543/api/product/5 \
  -H "Content-Type: application/json" \
  -d "{\"harga\":135000,\"stok\":12}"
```

```bash
curl.exe -i -X DELETE http://localhost:6543/api/product/5
```

Contoh respons validasi Marshmallow saat `harga` bernilai 0:

```json
{
  "status": "error",
  "message": "Data produk tidak valid",
  "errors": {"harga": ["Harga harus lebih dari 0"]}
}
```

## Validasi dan service layer

- Marshmallow memvalidasi tipe data, field wajib, panjang teks, dan rentang
  nilai (`harga > 0`, `stok >= 0`). Hasil validasi dipakai langsung oleh
  service layer, sedangkan `schema.dump()` dipakai untuk membentuk JSON
  keluaran.
- Service layer berisi aturan bisnis: nama kategori unik (tanpa membedakan
  huruf besar/kecil), kategori harus ada saat membuat produk, dan kategori
  tidak boleh dihapus selama masih memiliki produk.
- View hanya menangani request/response HTTP: membaca body, memanggil
  service, lalu menerjemahkan error service menjadi status `400`/`404`.

## Menjalankan pytest

```bash
pytest -v
```

Test memakai database SQLite sementara (dibuat dan dimigrasi otomatis per
test), sehingga database utama tidak tersentuh.

Hasil saat ini:

```
tests/test_category.py::test_tambah_dan_daftar_kategori PASSED
tests/test_category.py::test_detail_kategori_tidak_ditemukan PASSED
tests/test_category.py::test_nama_kategori_kosong_ditolak PASSED
tests/test_category.py::test_nama_kategori_duplikat_ditolak PASSED
tests/test_category.py::test_ubah_dan_hapus_kategori PASSED
tests/test_product.py::test_crud_produk PASSED
tests/test_product.py::test_harga_nol_ditolak PASSED
tests/test_product.py::test_stok_negatif_ditolak PASSED
tests/test_product.py::test_kategori_tidak_ada_ditolak PASSED
tests/test_product.py::test_kategori_berisi_produk_tidak_bisa_dihapus PASSED
```

## Frontend React (bonus)

Bagian bonus frontend React tidak dikerjakan pada tugas ini.

## Berkas yang tidak diunggah

`.gitignore` sudah mengecualikan `venv/`, `.env`, `__pycache__/`,
`*.pyc`, `*.sqlite`, `node_modules/`, dan `.pytest_cache/`.
