"""View controller CRUD untuk data produk."""

from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

from pyramid_katalog.schemas.product import ProductSchema
from pyramid_katalog.services import ConflictError, NotFoundError
from pyramid_katalog.services import product as service

schema = ProductSchema()


def _ambil_body(request):
    """Ambil body JSON request dan pastikan berbentuk objek.

    Args:
        request (Request): request Pyramid.

    Raises:
        HTTPBadRequest: jika body bukan JSON objek yang valid.

    Returns:
        dict: isi body request.
    """
    try:
        body = request.json_body
    except ValueError:
        raise HTTPBadRequest(json_body={
            "status": "error",
            "message": "Body request harus berupa JSON yang valid",
        })
    if not isinstance(body, dict):
        raise HTTPBadRequest(json_body={
            "status": "error",
            "message": "Body request harus berupa objek JSON",
        })
    return body


def _validasi(data, partial=False):
    """Validasi data produk memakai Marshmallow.

    Args:
        data (dict): data dari klien.
        partial (bool): True saat update agar field boleh sebagian.

    Raises:
        HTTPBadRequest: jika data tidak lolos validasi.

    Returns:
        dict: data bersih hasil validasi.
    """
    try:
        return schema.load(data, partial=partial)
    except ValidationError as error:
        raise HTTPBadRequest(json_body={
            "status": "error",
            "message": "Data produk tidak valid",
            "errors": error.messages,
        })


def _id_dari_url(request):
    """Ambil id produk dari URL.

    Args:
        request (Request): request dengan matchdict berisi id.

    Raises:
        HTTPNotFound: jika id bukan bilangan bulat.

    Returns:
        int: id produk.
    """
    try:
        return int(request.matchdict["id"])
    except (KeyError, TypeError, ValueError):
        raise HTTPNotFound(json_body={
            "status": "error",
            "message": "ID produk tidak valid",
        })


@view_config(route_name="product_collection", renderer="json")
def daftar_produk(request):
    """GET /api/product - tampilkan seluruh produk."""
    daftar = service.list_products(request.dbsession)
    return {
        "status": "success",
        "total": len(daftar),
        "data": schema.dump(daftar, many=True),
    }


@view_config(route_name="product_detail", renderer="json")
def detail_produk(request):
    """GET /api/product/{id} - detail satu produk."""
    try:
        product = service.get_product(
            request.dbsession, _id_dari_url(request))
    except NotFoundError as error:
        raise HTTPNotFound(json_body={
            "status": "error", "message": str(error)})
    return {"status": "success", "data": schema.dump(product)}


@view_config(route_name="product_create", renderer="json")
def tambah_produk(request):
    """POST /api/product - tambah produk baru."""
    data = _validasi(_ambil_body(request))

    try:
        product = service.create_product(request.dbsession, data)
    except ConflictError as error:
        raise HTTPBadRequest(json_body={
            "status": "error", "message": str(error)})

    return {
        "status": "success",
        "message": "Produk berhasil ditambahkan",
        "data": schema.dump(product),
    }


@view_config(route_name="product_update", renderer="json")
def ubah_produk(request):
    """PUT /api/product/{id} - perbarui produk."""
    product_id = _id_dari_url(request)
    body = _ambil_body(request)

    if not body:
        raise HTTPBadRequest(json_body={
            "status": "error",
            "message": "Tidak ada field yang dikirim untuk diperbarui",
        })

    data = _validasi(body, partial=True)

    try:
        product = service.update_product(
            request.dbsession, product_id, data)
    except NotFoundError as error:
        raise HTTPNotFound(json_body={
            "status": "error", "message": str(error)})
    except ConflictError as error:
        raise HTTPBadRequest(json_body={
            "status": "error", "message": str(error)})

    return {
        "status": "success",
        "message": "Produk berhasil diperbarui",
        "data": schema.dump(product),
    }


@view_config(route_name="product_delete", renderer="json")
def hapus_produk(request):
    """DELETE /api/product/{id} - hapus produk."""
    try:
        data = service.delete_product(
            request.dbsession, _id_dari_url(request))
    except NotFoundError as error:
        raise HTTPNotFound(json_body={
            "status": "error", "message": str(error)})

    return {
        "status": "success",
        "message": "Produk berhasil dihapus",
        "data": data,
    }
