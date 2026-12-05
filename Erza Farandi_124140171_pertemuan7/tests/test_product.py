"""Pengujian endpoint /api/product."""


def _buat_kategori(app, nama="Elektronik"):
    """Buat satu kategori dan kembalikan id-nya."""
    return app.post_json("/api/category", {"nama": nama}).json["data"]["id"]


def test_crud_produk(app):
    """Uji alur lengkap CRUD produk beserta relasi kategorinya."""
    category_id = _buat_kategori(app)

    tambah = app.post_json("/api/product", {
        "nama": "Laptop ASUS",
        "harga": 8500000,
        "stok": 5,
        "category_id": category_id,
    })
    assert tambah.status_int == 200
    produk = tambah.json["data"]
    assert produk["category"]["nama"] == "Elektronik"

    daftar = app.get("/api/product").json
    assert daftar["total"] == 1

    detail = app.get(f"/api/product/{produk['id']}").json
    assert detail["data"]["harga"] == 8500000

    ubah = app.put_json(
        f"/api/product/{produk['id']}", {"harga": 7999000, "stok": 8})
    assert ubah.json["data"]["harga"] == 7999000
    assert ubah.json["data"]["stok"] == 8

    hapus = app.delete(f"/api/product/{produk['id']}")
    assert hapus.json["data"]["id"] == produk["id"]
    app.get(f"/api/product/{produk['id']}", status=404)


def test_harga_nol_ditolak(app):
    """Harga 0 tidak lolos validasi Marshmallow."""
    category_id = _buat_kategori(app)
    respons = app.post_json("/api/product", {
        "nama": "Mouse",
        "harga": 0,
        "category_id": category_id,
    }, status=400)
    assert "harga" in respons.json["errors"]


def test_stok_negatif_ditolak(app):
    """Stok negatif tidak lolos validasi Marshmallow."""
    category_id = _buat_kategori(app)
    respons = app.post_json("/api/product", {
        "nama": "Mouse",
        "harga": 100000,
        "stok": -1,
        "category_id": category_id,
    }, status=400)
    assert "stok" in respons.json["errors"]


def test_kategori_tidak_ada_ditolak(app):
    """category_id yang tidak ada ditolak service layer."""
    respons = app.post_json("/api/product", {
        "nama": "Mouse",
        "harga": 100000,
        "category_id": 999,
    }, status=400)
    assert "tidak ditemukan" in respons.json["message"]


def test_kategori_berisi_produk_tidak_bisa_dihapus(app):
    """Kategori yang masih punya produk tidak boleh dihapus."""
    category_id = _buat_kategori(app)
    app.post_json("/api/product", {
        "nama": "Mouse",
        "harga": 100000,
        "category_id": category_id,
    })

    respons = app.delete(f"/api/category/{category_id}", status=400)
    assert "masih dipakai" in respons.json["message"]
