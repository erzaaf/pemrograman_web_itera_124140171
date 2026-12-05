"""Pengujian endpoint /api/category."""


def test_tambah_dan_daftar_kategori(app):
    """POST kategori valid lalu GET daftar mengembalikan data itu."""
    respons = app.post_json("/api/category", {
        "nama": "Elektronik",
        "deskripsi": "Perangkat elektronik",
    })
    assert respons.status_int == 200
    assert respons.json["data"]["nama"] == "Elektronik"

    daftar = app.get("/api/category").json
    assert daftar["total"] == 1
    assert daftar["data"][0]["deskripsi"] == "Perangkat elektronik"


def test_detail_kategori_tidak_ditemukan(app):
    """GET kategori dengan id yang tidak ada mengembalikan 404."""
    respons = app.get("/api/category/999", status=404)
    assert respons.json["status"] == "error"


def test_nama_kategori_kosong_ditolak(app):
    """POST kategori dengan nama kosong mengembalikan 400."""
    respons = app.post_json("/api/category", {"nama": ""}, status=400)
    assert "nama" in respons.json["errors"]


def test_nama_kategori_duplikat_ditolak(app):
    """Nama kategori yang sama (beda huruf besar/kecil) ditolak."""
    app.post_json("/api/category", {"nama": "Pakaian"})
    respons = app.post_json(
        "/api/category", {"nama": "pakaian"}, status=400)
    assert "sudah ada" in respons.json["message"]


def test_ubah_dan_hapus_kategori(app):
    """PUT lalu DELETE kategori berjalan dan data hilang dari database."""
    kategori = app.post_json(
        "/api/category", {"nama": "Pakaian"}).json["data"]

    ubah = app.put_json(
        f"/api/category/{kategori['id']}", {"nama": "Fashion"})
    assert ubah.json["data"]["nama"] == "Fashion"

    hapus = app.delete(f"/api/category/{kategori['id']}")
    assert hapus.json["data"]["id"] == kategori["id"]

    app.get(f"/api/category/{kategori['id']}", status=404)
