"""Daftar route (URL dispatch) aplikasi RESTful API Katalog."""


def includeme(config):
    """Daftarkan seluruh route beserta predikat request_method.

    Args:
        config (Configurator): konfigurator Pyramid.
    """
    config.add_route("home", "/")

    # Endpoint koleksi kategori
    config.add_route(
        "category_collection", "/api/category", request_method="GET")
    config.add_route(
        "category_create", "/api/category", request_method="POST")

    # Endpoint detail kategori
    config.add_route(
        "category_detail", "/api/category/{id}", request_method="GET")
    config.add_route(
        "category_update", "/api/category/{id}", request_method="PUT")
    config.add_route(
        "category_delete", "/api/category/{id}", request_method="DELETE")

    # Endpoint koleksi produk
    config.add_route(
        "product_collection", "/api/product", request_method="GET")
    config.add_route(
        "product_create", "/api/product", request_method="POST")

    # Endpoint detail produk
    config.add_route(
        "product_detail", "/api/product/{id}", request_method="GET")
    config.add_route(
        "product_update", "/api/product/{id}", request_method="PUT")
    config.add_route(
        "product_delete", "/api/product/{id}", request_method="DELETE")
