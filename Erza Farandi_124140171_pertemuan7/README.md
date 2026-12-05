# RESTful API Katalog Produk — Pyramid

**Erza Farandi** · NIM **124140171** · Kelas Praktikum **RB**

REST API pengelolaan **Kategori** dan **Produk** yang dibangun dengan
arsitektur berlapis: Models (SQLAlchemy ORM) → Services (logika bisnis) →
Schemas (validasi Marshmallow) → Views (endpoint REST), dengan migrasi
skema oleh Alembic.

Kode proyek ada di folder `pyramid_katalog/`.

## Relasi Model

```
category                            product
+----------------------+            +---------------------------+
| id (PK)              | 1        N | id (PK)                   |
| nama (UNIQUE)        |------------| nama                      |
| deskripsi            |            | harga                     |
+----------------------+            | stok                      |
                                    | category_id (FK, INDEX)   |
                                    +---------------------------+
```

- **One-to-many**: satu `Category` memiliki banyak `Product`; setiap
  `Product` wajib punya satu `Category`.
- Foreign key `product.category_id → category.id` dengan index.
- Di SQLAlchemy: `Category.products = relationship('Product',
  back_populates='category')` dan `Product.category =
  relationship('Category', back_populates='products')`.
- Aturan bisnis (dijalankan di service layer):
  - Nama kategori unik, tanpa membedakan huruf besar/kecil.
  - `category_id` harus menunjuk kategori yang benar-benar ada.
  - Kategori **ditolak dihapus** (400) selama masih memiliki produk.
  - `harga` harus lebih dari 0 dan `stok` tidak boleh negatif
    (validasi Marshmallow).

## Struktur Proyek

```
Erza Farandi_124140171_pertemuan7/
├── development.ini / production.ini    # config PasteDeploy + bagian [alembic]
├── setup.py                            # paket + entry point initialize_db
├── README.md
├── .gitignore
├── .env                                # konfigurasi lokal (tidak diunggah)
├── pyramid_katalog/
│   ├── __init__.py                     # entry point Pyramid + DATABASE_URL
│   ├── routes.py                       # URL dispatch + request_method
│   ├── models/                         # meta.py, category.py, product.py
│   ├── schemas/                        # validasi Marshmallow
│   ├── services/                       # logika bisnis kategori & produk
│   ├── views/                          # endpoint CRUD, default.py
│   ├── alembic/                        # env.py + versions/ (2 migrasi)
│   └── scripts/initialize_db.py        # seeding data awal
└── tests/                              # conftest.py, test_category.py,
                                        # test_product.py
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

Buat berkas `.env` di root proyek, lalu sesuaikan:

```env
# SQLite untuk pengembangan lokal
DATABASE_URL=sqlite:///pyramid_katalog.sqlite
```

Untuk PostgreSQL:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/pyramid_katalog
```

`pyramid_katalog/__init__.py` dan `pyramid_katalog/alembic/env.py` membaca
`DATABASE_URL` dari `.env`. Bila variabel itu kosong, aplikasi memakai
`sqlalchemy.url` pada `development.ini`/`production.ini`.

Berkas `.env` **tidak** disertakan di repository (lihat `.gitignore`).

## Migrasi Alembic

Konfigurasi Alembic ada di bagian `[alembic]` pada `development.ini` dan
`production.ini`, jadi tidak perlu berkas `alembic.ini` terpisah.

```bash
# menerapkan migrasi yang sudah ada (membuat tabel category & product)
alembic -c development.ini upgrade head

# cek revisi yang sedang aktif
alembic -c development.ini current

# membuat migrasi baru setelah model diubah
alembic -c development.ini revision --autogenerate -m "pesan perubahan"
```

Migrasi yang tersedia:

1. `20261129_create_category_table.py` — membuat tabel `category`.
2. `20261129_create_product_table.py` — membuat tabel `product`, foreign
   key `category_id`, dan index `ix_product_category_id`.

## Menjalankan server

Isi data awal (3 kategori dan 4 produk, idempoten):

```bash
python -m pyramid_katalog.scripts.initialize_db development.ini
```

Jalankan server:

```bash
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`.

## Endpoint

| Method | Endpoint | Keterangan | Sukses |
|---|---|---|---|
| GET | `/` | Status layanan dan daftar endpoint | 200 |
| GET | `/api/category` | Semua kategori | 200 |
| POST | `/api/category` | Buat kategori (nama unik) | 200 |
| GET | `/api/category/{id}` | Detail kategori | 200 |
| PUT | `/api/category/{id}` | Update parsial kategori | 200 |
| DELETE | `/api/category/{id}` | Hapus kategori (400 jika masih ada produk) | 200 |
| GET | `/api/product` | Semua produk + kategori (nested) | 200 |
| POST | `/api/product` | Buat produk (cek kategori ada) | 200 |
| GET | `/api/product/{id}` | Detail produk + kategori (nested) | 200 |
| PUT | `/api/product/{id}` | Update parsial produk | 200 |
| DELETE | `/api/product/{id}` | Hapus produk | 200 |

Field wajib kategori: `nama`. Field wajib produk: `nama`, `harga`,
`category_id`; `stok` opsional dengan nilai bawaan `0`.

Error dikembalikan dalam format JSON, misalnya:

```json
{
  "status": "error",
  "message": "Data produk tidak valid",
  "errors": {"harga": ["Harga harus lebih dari 0"]}
}
```

## Menjalankan Test

```bash
pytest -v
```

Test memakai database SQLite sementara yang dibuat dan dimigrasi otomatis
untuk setiap test, sehingga database pengembangan tidak tersentuh.
Terdapat 10 test yang mencakup CRUD kategori dan produk, relasi
kategori–produk, validasi Marshmallow, nama kategori duplikat, kategori
tidak ditemukan, dan penolakan hapus kategori yang masih berisi produk.

Hasil saat ini:

```
10 passed
```

## Bukti Pengujian Manual

Pengujian dengan `curl.exe` di PowerShell terhadap server yang berjalan:

| Skenario | Status |
|---|---|
| `GET /api/category` (3 kategori hasil seeding) | 200 |
| `GET /api/product` (4 produk + data kategori nested) | 200 |
| `POST /api/category` data valid | 200 |
| `POST /api/category` nama duplikat (`elektronik`) | 400 |
| `POST /api/product` dengan `harga: 0` | 400 |
| `PUT /api/product/{id}` ubah harga dan stok | 200 |
| `DELETE /api/category/{id}` yang masih punya produk | 400 |
| `DELETE /api/product/{id}` lalu `DELETE` kategorinya | 200 |

## Catatan Implementasi

1. **Service layer** memegang seluruh aturan bisnis (`services/`), sehingga
   view hanya membaca request, memanggil service, dan menerjemahkan error
   menjadi status HTTP `400`/`404`.
2. **Validasi dua arah**: Marshmallow memvalidasi masukan (`schema.load`)
   dan membentuk keluaran JSON (`schema.dump`), termasuk objek `category`
   di dalam setiap produk.
3. **Migrasi** dijalankan lewat Alembic dengan konfigurasi `[alembic]` di
   berkas `.ini`; `initialize_db` hanya mengisi data awal.
4. **Isolasi test**: `tests/conftest.py` membuat database sementara dan
   menjalankan `alembic upgrade head` sebelum aplikasi diuji.
5. **Bonus React** tidak dikerjakan pada tugas ini.

## Berkas yang Tidak Diunggah

`.gitignore` mengecualikan:

```
venv/            (virtual environment)
.env             (kredensial/konfigurasi lokal)
__pycache__/     (cache bytecode Python)
*.pyc            (bytecode Python)
*.sqlite         (database lokal)
node_modules/    (dependensi npm, bila ada frontend)
.pytest_cache/   (cache pytest)
*.egg-info/      (metadata paket)
```
