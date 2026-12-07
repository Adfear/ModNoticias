"""Rutas de compatibilidad y recursos técnicos de la aplicación web."""

import re

from django.conf import settings
from django.http import FileResponse
from django.shortcuts import redirect


def pagina_antigua(request, pagina):
    """Redirige enlaces .html antiguos sin aceptar rutas arbitrarias como ID."""
    identificador = request.GET.get("id", "genesis")
    if not re.fullmatch(r"[-a-zA-Z0-9_]+", identificador):
        identificador = "genesis"
    if pagina == "historia":
        return redirect("noticias:articulo", slug=identificador)
    if pagina == "mod":
        return redirect("noticias:mod", slug=identificador)
    rutas = {
        "index": "inicio",
        "historias": "historias",
        "mods": "mods",
        "colecciones": "colecciones",
        "creadores": "creadores",
    }
    return redirect("noticias:" + rutas[pagina])


def manifiesto(request):
    archivo = settings.BASE_DIR / "static/manifest.webmanifest"
    return FileResponse(archivo.open("rb"), content_type="application/manifest+json")


def trabajador_servicio(request):
    archivo = settings.BASE_DIR / "static/service-worker.js"
    respuesta = FileResponse(archivo.open("rb"), content_type="application/javascript")
    respuesta["Cache-Control"] = "no-cache"
    return respuesta
