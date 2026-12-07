"""Fachada de compatibilidad: las vistas están separadas en ``http_views``."""

from .http_views.accounts import acceso, mi_espacio, registro, salir
from .http_views.library import biblioteca_cuenta, catalogo_biblioteca
from .http_views.public import (
    cambiar_idioma,
    catalogo,
    colecciones,
    creadores,
    detalle_articulo,
    detalle_mod,
    enlaces_apoyo,
    inicio,
    proponer_mod,
    privacidad,
    reportar_ficha,
)
from .http_views.system import manifiesto, pagina_antigua, trabajador_servicio
from .selectors import articulos_publicados, mods_publicados

__all__ = [
    "acceso",
    "articulos_publicados",
    "biblioteca_cuenta",
    "cambiar_idioma",
    "catalogo",
    "catalogo_biblioteca",
    "colecciones",
    "creadores",
    "detalle_articulo",
    "detalle_mod",
    "enlaces_apoyo",
    "inicio",
    "manifiesto",
    "mi_espacio",
    "mods_publicados",
    "pagina_antigua",
    "proponer_mod",
    "privacidad",
    "reportar_ficha",
    "registro",
    "salir",
    "trabajador_servicio",
]
