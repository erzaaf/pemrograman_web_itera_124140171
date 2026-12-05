"""Skema Marshmallow untuk data kategori."""

from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
    """Validasi masukan dan format keluaran data kategori."""

    id = fields.Int(dump_only=True)
    nama = fields.Str(
        required=True,
        validate=validate.Length(
            min=1, max=100, error="Nama harus 1-100 karakter"),
    )
    deskripsi = fields.Str(
        load_default=None,
        allow_none=True,
        validate=validate.Length(
            max=255, error="Deskripsi maksimal 255 karakter"),
    )
