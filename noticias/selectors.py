"""Consultas comunes para mostrar solo contenido visible al público."""

from django.db.models import Case, Q, When

from .models import Article, Mod


def articulos_publicados():
    """Devuelve artículos publicados; los borradores no salen en las vistas públicas."""
    return Article.objects.filter(status=Article.Status.PUBLISHED)


def mods_publicados():
    """Carga también los datos relacionados que usan las fichas y las tarjetas."""
    return Mod.objects.filter(published=True).select_related("game", "creator")


def mods_relacionados(mod, cantidad=3):
    """Prioriza fichas publicadas del mismo juego y completa por género."""
    criterios = Q(game_id=mod.game_id)
    if mod.genre:
        criterios |= Q(genre=mod.genre)
    return (
        mods_publicados()
        .exclude(pk=mod.pk)
        .filter(criterios)
        .order_by(
            Case(When(game_id=mod.game_id, then=0), default=1),
            "-published_at",
            "pk",
        )[:cantidad]
    )
