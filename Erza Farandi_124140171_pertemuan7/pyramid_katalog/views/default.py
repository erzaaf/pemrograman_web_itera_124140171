"""View default: halaman informasi API."""

from pyramid.view import view_config


@view_config(route_name="home", renderer="json")
def home(request):
    """GET / - informasi singkat dan daftar endpoint API.

    Args:
        request (Request): request Pyramid.

    Returns:
        dict: nama aplikasi, versi, dan daftar endpoint.
    """
    return {
        "aplikasi": "RESTful API Katalog Produk",
        "versi": "1.0",
        "endpoints": {
            "category": [
                "GET    /api/category",
                "GET    /api/category/{id}",
                "POST   /api/category",
                "PUT    /api/category/{id}",
                "DELETE /api/category/{id}",
            ],
            "product": [
                "GET    /api/product",
                "GET    /api/product/{id}",
                "POST   /api/product",
                "PUT    /api/product/{id}",
                "DELETE /api/product/{id}",
            ],
        },
    }
