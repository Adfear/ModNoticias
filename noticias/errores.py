from django.shortcuts import render


def _render_error(request, code, exception=None):
    referencia = request.headers.get("X-Request-ID", "").strip()
    if len(referencia) > 80 or any(
        not caracter.isascii()
        or not (caracter.isalnum() or caracter in "-_.:")
        for caracter in referencia
    ):
        referencia = ""
    return render(
        request,
        f"noticias/errores/{code}.html",
        {"error_code": code, "request_id": referencia},
        status=code,
    )


def error_400(request, exception=None):
    return _render_error(request, 400, exception)


def error_403(request, exception=None, reason=None):
    return _render_error(request, 403, exception)


def error_404(request, exception=None):
    return _render_error(request, 404, exception)


def error_500(request, exception=None):
    return _render_error(request, 500, exception)
