"""Service layer: logika bisnis dipisahkan dari view."""


class ServiceError(Exception):
    """Kesalahan umum pada lapisan service."""


class NotFoundError(ServiceError):
    """Data yang diminta tidak ditemukan."""


class ConflictError(ServiceError):
    """Data bentrok dengan aturan bisnis."""
