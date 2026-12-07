from django.conf import settings
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404

from .errores import error_400, error_403, error_404, error_500


class PaginasErrorMiddleware:
    """Renderiza errores esperables con el diseño de ModNoticias incluso en DEBUG."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if isinstance(exception, Http404):
            return error_404(request, exception)
        if isinstance(exception, PermissionDenied):
            return error_403(request, exception)
        if isinstance(exception, SuspiciousOperation):
            return error_400(request, exception)
        if not settings.DEBUG:
            return error_500(request, exception)
        return None
