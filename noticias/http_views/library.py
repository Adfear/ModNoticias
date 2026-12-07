"""API pública de metadatos y sincronización privada de bibliotecas."""

import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods

from noticias.models import Game, UserLibrary, biblioteca_vacia
from noticias.selectors import articulos_publicados, mods_publicados


@require_GET
def catalogo_biblioteca(request):
    """Resuelve solo los identificadores solicitados a fichas que sigan publicadas."""
    identificadores_mod = request.GET.get("mods", "").split(",")[:200]
    identificadores_articulo = request.GET.get("stories", "").split(",")[:200]
    mods = {
        mod.slug: {
            "title": mod.display_title,
            "game": mod.display_game,
            "url": mod.get_absolute_url(),
        }
        for mod in mods_publicados().filter(slug__in=identificadores_mod)
    }
    articulos = {
        articulo.slug: {
            "title": articulo.display_title,
            "category": articulo.display_category,
            "byline": articulo.display_byline,
            "url": articulo.get_absolute_url(),
        }
        for articulo in articulos_publicados().filter(slug__in=identificadores_articulo)
    }
    return JsonResponse({"mods": mods, "articles": articulos})


def _ids_publicados(values, queryset, limit):
    """Limita y valida slugs recibidos antes de guardar referencias en la cuenta."""
    if not isinstance(values, list):
        return None
    candidatos = list(dict.fromkeys(
        value for value in values
        if isinstance(value, str) and value and len(value) <= 100
    ))[:limit]
    permitidos = set(queryset.filter(slug__in=candidatos).values_list("slug", flat=True))
    return [value for value in candidatos if value in permitidos]


def _limpiar_colecciones(values, juegos_validos, mods_validos):
    """Acepta solo colecciones con forma válida y elementos publicados."""
    if not isinstance(values, list):
        return None
    colecciones = []
    for item in values[:100]:
        if not isinstance(item, dict):
            continue
        identificador = item.get("id")
        nombre = item.get("name")
        juego = item.get("game")
        mods = item.get("mods", [])
        if (
            not isinstance(identificador, str)
            or not identificador
            or len(identificador) > 80
            or not isinstance(nombre, str)
            or not nombre.strip()
            or not isinstance(juego, str)
            or juego not in juegos_validos
            or not isinstance(mods, list)
        ):
            continue
        mods_lista = list(dict.fromkeys(
            slug for slug in mods if isinstance(slug, str) and slug in mods_validos
        ))[:500]
        colecciones.append({
            "id": identificador,
            "name": nombre.strip()[:60],
            "game": juegos_validos[juego],
            "mods": mods_lista,
        })
    return colecciones


def _nombres_juegos_localizados():
    """Asocia los títulos ES/EN/GL con el nombre que corresponde a la petición."""
    nombres = {}
    for juego in Game.objects.all():
        for alias in (juego.title_en, juego.title_gl, juego.title):
            if alias:
                nombres[alias] = juego.display_title
    return nombres


@login_required
@ensure_csrf_cookie
@require_http_methods(["GET", "PUT"])
def biblioteca_cuenta(request):
    """Lee o actualiza la biblioteca privada del usuario autenticado."""
    biblioteca, _creada = UserLibrary.objects.get_or_create(user=request.user)
    juegos_validos = _nombres_juegos_localizados()
    if request.method == "GET":
        datos = biblioteca.data or biblioteca_vacia()
        if not isinstance(datos, dict):
            datos = biblioteca_vacia()
        colecciones = datos.get("collections", [])
        if isinstance(colecciones, list):
            for coleccion in colecciones:
                if not isinstance(coleccion, dict):
                    continue
                nombre_juego = coleccion.get("game")
                if isinstance(nombre_juego, str):
                    coleccion["game"] = juegos_validos.get(nombre_juego, nombre_juego)
        return JsonResponse(datos)

    try:
        recibido = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "El contenido enviado no es JSON válido."}, status=400)
    if not isinstance(recibido, dict):
        return JsonResponse({"error": "Formato de biblioteca no válido."}, status=400)

    favoritos = _ids_publicados(recibido.get("favorites", []), mods_publicados(), 500)
    historias = _ids_publicados(recibido.get("stories", []), articulos_publicados(), 500)
    if favoritos is None or historias is None:
        return JsonResponse({"error": "Formato de biblioteca no válido."}, status=400)

    mods_validos = set(mods_publicados().values_list("slug", flat=True))
    colecciones = _limpiar_colecciones(
        recibido.get("collections", []), juegos_validos, mods_validos,
    )
    if colecciones is None:
        return JsonResponse({"error": "Formato de biblioteca no válido."}, status=400)

    biblioteca.data = {
        "collections": colecciones,
        "favorites": favoritos,
        "stories": historias,
    }
    biblioteca.save(update_fields=["data", "updated_at"])
    return JsonResponse({"ok": True, "updated_at": biblioteca.updated_at.isoformat()})
