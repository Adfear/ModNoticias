"""Feed RSS de las publicaciones visibles de ModNoticias."""

from datetime import datetime, timezone as datetime_timezone

from django.contrib.syndication.views import Feed
from django.utils.html import strip_tags
from django.utils.translation import gettext_lazy as _

from .models import Article
from .selectors import articulos_publicados, mods_publicados


class PublicacionesRecientesFeed(Feed):
    title = _("ModNoticias — Publicaciones recientes")
    link = "/"
    description = _(
        "Mods, reportajes y relatos sobre la cultura de los videojuegos."
    )

    def items(self):
        articulos = list(
            articulos_publicados().order_by("-published_at", "-pk")[:30]
        )
        mods = list(mods_publicados().order_by("-published_at", "-pk")[:30])
        fecha_minima = datetime.min.replace(tzinfo=datetime_timezone.utc)
        return sorted(
            [*articulos, *mods],
            key=lambda item: item.published_at or fecha_minima,
            reverse=True,
        )[:30]

    def item_title(self, item):
        return item.display_title

    def item_description(self, item):
        return strip_tags(item.display_summary)

    def item_link(self, item):
        return item.get_absolute_url()

    def item_pubdate(self, item):
        return item.published_at

    def item_author_name(self, item):
        if isinstance(item, Article):
            return item.display_byline
        return item.display_creator

    def item_categories(self, item):
        return [item.display_category if isinstance(item, Article) else item.display_genre]
