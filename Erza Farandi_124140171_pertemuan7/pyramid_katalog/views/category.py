"""View controller CRUD untuk data kategori."""

from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

from pyramid_katalog.schemas.category import CategorySchema
from pyramid_katalog.services import ConflictError, NotFoundError
from pyramid_katalog.services import category as service

schema = CategorySchema()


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
    """Validasi data kategori memakai Marshmallow.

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
            "message": "Data kategori tidak valid",
            "errors": error.messages,
        })


def _id_dari_url(request):
    """Ambil id kategori dari URL.

    Args:
        request (Request): request dengan matchdict berisi id.

    Raises:
        HTTPNotFound: jika id bukan bilangan bulat.

    Returns:
        int: id kategori.
    """
    try:
        return int(request.matchdict["id"])
    except (KeyError, TypeError, ValueError):
        raise HTTPNotFound(json_body={
            "status": "error",
            "message": "ID kategori tidak valid",
        })


@view_config(route_name="category_collection", renderer="json")
def daftar_kategori(request):
    """GET /api/category - tampilkan seluruh kategori."""
    daftar = service.list_categories(request.dbsession)
    return {
        "status": "success",
        "total": len(daftar),
        "data": schema.dump(daftar, many=True),
    }


@view_config(route_name="category_detail", renderer="json")
def detail_kategori(request):
    """GET /api/category/{id} - detail satu kategori."""
    try:
        category = service.get_category(
            request.dbsession, _id_dari_url(request))
    except NotFoundError as error:
        raise HTTPNotFound(json_body={
            "status": "error", "message": str(error)})
    return {"status": "success", "data": schema.dump(category)}


@view_config(route_name="category_create", renderer="json")
def tambah_kategori(request):
    """POST /api/category - tambah kategori baru."""
    data = _validasi(_ambil_body(request))

    try:
        category = service.create_category(request.dbsession, data)
    except ConflictError as error:
        raise HTTPBadRequest(json_body={
            "status": "error", "message": str(error)})

    return {
        "status": "success",
        "message": "Kategori berhasil ditambahkan",
        "data": schema.dump(category),
    }


@view_config(route_name="category_update", renderer="json")
def ubah_kategori(request):
    """PUT /api/category/{id} - perbarui kategori."""
    category_id = _id_dari_url(request)
    body = _ambil_body(request)

    if not body:
        raise HTTPBadRequest(json_body={
            "status": "error",
            "message": "Tidak ada field yang dikirim untuk diperbarui",
        })

    data = _validasi(body, partial=True)

    try:
        category = service.update_category(
            request.dbsession, category_id, data)
    except NotFoundError as error:
        raise HTTPNotFound(json_body={
            "status": "error", "message": str(error)})
    except ConflictError as error:
        raise HTTPBadRequest(json_body={
            "status": "error", "message": str(error)})

    return {
        "status": "success",
        "message": "Kategori berhasil diperbarui",
        "data": schema.dump(category),
    }


@view_config(route_name="category_delete", renderer="json")
def hapus_kategori(request):
    """DELETE /api/category/{id} - hapus kategori."""
    try:
        data = service.delete_category(
            request.dbsession, _id_dari_url(request))
    except NotFoundError as error:
        raise HTTPNotFound(json_body={
            "status": "error", "message": str(error)})
    except ConflictError as error:
        raise HTTPBadRequest(json_body={
            "status": "error", "message": str(error)})

    return {
        "status": "success",
        "message": "Kategori berhasil dihapus",
        "data": data,
    }
