"""Skema Marshmallow untuk data produk."""

from marshmallow import Schema, fields, validate

from pyramid_katalog.schemas.category import CategorySchema


class ProductSchema(Schema):
    """Validasi masukan dan format keluaran data produk.

    Field ``category`` hanya dipakai saat serialisasi keluaran agar
    klien bisa melihat kategori tanpa request tambahan.
    """

    id = fields.Int(dump_only=True)
    nama = fields.Str(
        required=True,
        validate=validate.Length(
            min=1, max=150, error="Nama harus 1-150 karakter"),
    )
    harga = fields.Int(
        required=True,
        validate=validate.Range(
            min=1, error="Harga harus lebih dari 0"),
    )
    stok = fields.Int(
        load_default=0,
        validate=validate.Range(
            min=0, error="Stok tidak boleh negatif"),
    )
    category_id = fields.Int(
        required=True,
        validate=validate.Range(
            min=1, error="category_id harus lebih dari 0"),
    )
    category = fields.Nested(CategorySchema, dump_only=True)
