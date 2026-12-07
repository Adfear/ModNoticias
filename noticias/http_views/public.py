"""Portada, catálogos, fichas y formularios públicos."""

from datetime import datetime, timezone as datetime_timezone
from urllib.parse import urlsplit

from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Case, CharField, F, Q, When
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import activate, get_language, gettext as _
from django.views.decorators.http import require_http_methods, require_POST

from noticias.forms import ContentReportForm, ModSuggestionForm
from noticias.models import Article, ContentReport, Creator, Game
from noticias.selectors import articulos_publicados, mods_publicados, mods_relacionados


@require_POST
def cambiar_idioma(request):
    """Guarda uno de los idiomas permitidos y vuelve a una ruta local segura."""
    idioma = request.POST.get("language", "")
    idiomas_disponibles = {codigo for codigo, _nombre in settings.LANGUAGES}
    if idioma in idiomas_disponibles:
        activate(idioma)

    destino = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        destino = "/"
    respuesta = redirect(destino)
    if idioma in idiomas_disponibles:
        respuesta.set_cookie(
            settings.LANGUAGE_COOKIE_NAME,
            idioma,
            max_age=60 * 60 * 24 * 365,
            path="/",
            samesite="Lax",
        )
    return respuesta
def enlaces_apoyo():
    """Oculta enlaces de apoyo vacíos o que no usen HTTPS."""
    opciones = [
        ("Patreon", "patreon"),
        ("Ko-fi", "kofi"),
        ("Instagram", "instagram"),
        ("YouTube", "youtube"),
        ("Bluesky", "bluesky"),
    ]
    enlaces = []
    for nombre, clave in opciones:
        url = settings.MODNOTICIAS_SUPPORT_URLS[clave]
        partes = urlsplit(url)
        enlaces.append({
            "nombre": nombre,
            "clave": clave,
            "url": url if partes.scheme == "https" and partes.netloc else "",
        })
    return enlaces


def _publicaciones_portada(cantidad=4):
    """Mezcla mods y artículos por fecha sin cargar todo el catálogo."""
    articulos = list(
        articulos_publicados().order_by("-published_at", "-pk")[: cantidad * 2]
    )
    mods = list(
        mods_publicados().order_by("-published_at", "position", "pk")[:cantidad]
    )
    minimo = datetime.min.replace(tzinfo=datetime_timezone.utc)
    publicaciones = sorted(
        [*articulos[:cantidad], *mods],
        key=lambda item: item.published_at or minimo,
        reverse=True,
    )[:cantidad]
    articulos_en_carrusel = {
        item.pk for item in publicaciones if isinstance(item, Article)
    }
    articulos_restantes = [
        item for item in articulos if item.pk not in articulos_en_carrusel
    ][:4]
    return publicaciones, articulos_restantes


def inicio(request):
    enlaces = enlaces_apoyo()
    publicaciones, articulos = _publicaciones_portada()
    mods = list(mods_publicados().filter(featured=True)[:4])
    imagen_publicacion = next(
        (item for item in publicaciones if item.url_imagen), None,
    )
    return render(request, "noticias/inicio.html", {
        "seccion": "inicio",
        "titulo": _("Mods para descubrir"),
        "meta_image": (
            request.build_absolute_uri(imagen_publicacion.url_imagen)
            if imagen_publicacion else ""
        ),
        "meta_image_alt": (
            imagen_publicacion.display_image_alt if imagen_publicacion else ""
        ),
        "publicaciones": publicaciones,
        "mods": mods,
        "articulos": articulos,
        "enlaces_apoyo": enlaces[:2],
        "enlaces_redes": enlaces[2:],
    })


def catalogo(request, *, tipo):
    """Comparte filtros y paginación entre el catálogo y el archivo de historias."""
    es_mod = tipo == "mods"
    busqueda = request.GET.get("q", "").strip()[:200]
    categoria = request.GET.get("category", "").strip()[:100]
    videojuego = request.GET.get("game", "").strip()[:10] if es_mod else ""
    elementos = mods_publicados() if es_mod else articulos_publicados()

    idioma = get_language()
    es_ingles = idioma.startswith("en")
    sufijo_idioma = "gl" if idioma.startswith("gl") else "en" if es_ingles else None
    campo_categoria_base = "genre" if es_mod else "category"
    campo_categoria = campo_categoria_base

    if sufijo_idioma:
        campo_traducido = f"{campo_categoria_base}_{sufijo_idioma}"
        campo_categoria = "_display_category"
        elementos = elementos.annotate(
            _display_category=Case(
                When(**{f"{campo_traducido}__gt": ""}, then=F(campo_traducido)),
                default=F(campo_categoria_base),
                output_field=CharField(),
            )
        )

    categorias = list(
        elementos.annotate(
            clave_categoria=F(campo_categoria_base),
            etiqueta_categoria=F(campo_categoria),
            categoria_en=F(f"{campo_categoria_base}_en"),
            categoria_gl=F(f"{campo_categoria_base}_gl"),
        )
        .values("clave_categoria", "etiqueta_categoria", "categoria_en", "categoria_gl")
        .distinct()
        .order_by("etiqueta_categoria")
    )
    # Accept legacy translated labels but keep each filter URL stable by base value.
    categorias_por_nombre = {}
    for opcion in categorias:
        for alias in (
            opcion["clave_categoria"],
            opcion["etiqueta_categoria"],
            opcion["categoria_en"],
            opcion["categoria_gl"],
        ):
            if alias:
                categorias_por_nombre.setdefault(alias, opcion["clave_categoria"])
    categoria = categorias_por_nombre.get(categoria, categoria)

    if busqueda:
        filtro = Q(title__icontains=busqueda) | Q(summary__icontains=busqueda)
        if es_mod:
            filtro |= (
                Q(category__icontains=busqueda)
                | Q(genre__icontains=busqueda)
                | Q(creator__name__icontains=busqueda)
            )
        else:
            filtro |= Q(body__icontains=busqueda) | Q(category__icontains=busqueda)
        if sufijo_idioma:
            filtro |= Q(**{f"title_{sufijo_idioma}__icontains": busqueda})
            filtro |= Q(**{f"summary_{sufijo_idioma}__icontains": busqueda})
        if es_mod:
            filtro |= Q(game__title__icontains=busqueda)
            if sufijo_idioma:
                filtro |= Q(**{f"game__title_{sufijo_idioma}__icontains": busqueda})
                filtro |= Q(**{f"genre_{sufijo_idioma}__icontains": busqueda})
                filtro |= Q(**{f"category_{sufijo_idioma}__icontains": busqueda})
                filtro |= Q(**{f"creator__name_{sufijo_idioma}__icontains": busqueda})
        elif sufijo_idioma:
            filtro |= Q(**{f"category_{sufijo_idioma}__icontains": busqueda})
            filtro |= Q(**{f"body_{sufijo_idioma}__icontains": busqueda})
        elementos = elementos.filter(filtro)

    if categoria:
        elementos = elementos.filter(**{campo_categoria_base: categoria})
    if videojuego.isdecimal():
        elementos = elementos.filter(game_id=int(videojuego))

    pagina = Paginator(elementos, 12).get_page(request.GET.get("page"))
    titulo = (
        (_("Mods") if es_mod else _("Stories"))
        if es_ingles
        else ("Mods" if es_mod else "Historias")
    )
    return render(request, "noticias/catalogo.html", {
        "seccion": tipo,
        "titulo": titulo,
        "es_mod": es_mod,
        "pagina": pagina,
        "categorias": categorias,
        "busqueda": busqueda,
        "categoria": categoria,
        "videojuego": videojuego,
        "juegos": Game.objects.filter(mods__published=True).distinct() if es_mod else (),
    })


def detalle_articulo(request, slug):
    articulo = get_object_or_404(articulos_publicados(), slug=slug)
    return render(request, "noticias/articulo.html", {
        "seccion": "historias",
        "titulo": articulo.display_title,
        "articulo": articulo,
        "meta_description": articulo.display_summary,
        "meta_image": (
            request.build_absolute_uri(articulo.url_imagen)
            if articulo.url_imagen else ""
        ),
        "meta_image_alt": articulo.display_image_alt,
        "meta_type": "article",
        "mods_relacionados": articulo.mods.filter(published=True).select_related(
            "game", "creator",
        ),
        **_contexto_reporte(request, "article", articulo),
    })


def detalle_mod(request, slug):
    mod = get_object_or_404(mods_publicados(), slug=slug)
    return render(request, "noticias/mod.html", {
        "seccion": "mods",
        "titulo": mod.display_title,
        "mod": mod,
        "mods_relacionados": mods_relacionados(mod),
        "meta_description": mod.display_summary,
        "meta_image": (
            request.build_absolute_uri(mod.url_imagen)
            if mod.url_imagen else ""
        ),
        "meta_image_alt": mod.display_image_alt,
        "meta_type": "article",
        **_contexto_reporte(request, "mod", mod),
    })


def _contexto_reporte(request, tipo, contenido, form=None, *, abierto=False):
    return {
        "report_form": form or ContentReportForm(),
        "report_action": reverse(
            "noticias:reportar_ficha",
            kwargs={"tipo": tipo, "slug": contenido.slug},
        ),
        "report_open": abierto,
        "report_sent": request.GET.get("reporte") == "enviado",
    }


@require_POST
def reportar_ficha(request, tipo, slug):
    """Recibe avisos de las fichas públicas de mods y artículos."""
    if tipo == "mod":
        contenido = get_object_or_404(mods_publicados(), slug=slug)
        plantilla = "noticias/mod.html"
        contexto = {"seccion": "mods", "titulo": contenido.display_title, "mod": contenido}
    elif tipo == "article":
        contenido = get_object_or_404(articulos_publicados(), slug=slug)
        plantilla = "noticias/articulo.html"
        contexto = {
            "seccion": "historias", "titulo": contenido.display_title,
            "articulo": contenido,
            "mods_relacionados": contenido.mods.filter(published=True).select_related(
                "game", "creator",
            ),
        }
    else:
        raise Http404

    form = ContentReportForm(request.POST)
    if form.is_valid():
        # Descarta envíos automatizados que rellenan el campo trampa.
        if not form.cleaned_data.get("fax_number"):
            aviso = form.save(commit=False)
            aviso.content_type = tipo
            aviso.content_title = contenido.display_title[:250]
            aviso.content_slug = contenido.slug
            aviso.content_path = contenido.get_absolute_url()
            aviso.save()
        return redirect(f"{contenido.get_absolute_url()}?reporte=enviado#reportar-ficha")

    contexto.update(_contexto_reporte(request, tipo, contenido, form, abierto=True))
    return render(request, plantilla, contexto)


def creadores(request):
    creadores_publicos = Creator.objects.exclude(description="").prefetch_related("mods")
    return render(request, "noticias/creadores.html", {
        "seccion": "creadores",
        "titulo": _("Creadores"),
        "creadores": creadores_publicos,
    })


def privacidad(request):
    return render(request, "noticias/privacidad.html", {
        "seccion": "privacidad",
        "titulo": _("Privacy and browser storage"),
        "privacy_contact": settings.MODNOTICIAS_PRIVACY_CONTACT,
    })


@require_http_methods(["GET", "POST"])
def proponer_mod(request):
    form = ModSuggestionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        # El campo trampa absorbe bots sin revelar que se descartó su propuesta.
        if not form.cleaned_data.get("fax_number"):
            form.save()
        return redirect(f"{reverse('noticias:proponer_mod')}?enviado=1")
    return render(request, "noticias/proponer_mod.html", {
        "seccion": "mods",
        "titulo": _("Suggest a mod"),
        "form": form,
        "enviado": request.GET.get("enviado") == "1",
    })


def colecciones(request):
    return render(request, "noticias/colecciones.html", {
        "seccion": "colecciones",
        "titulo": _("Mi colección"),
        "juegos": Game.objects.all(),
    })
