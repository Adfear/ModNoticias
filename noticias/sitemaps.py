"""Sitemap público y reglas de rastreo para buscadores."""

from xml.etree import ElementTree

from django.http import HttpResponse
from django.urls import reverse

from .selectors import articulos_publicados, mods_publicados


NAMESPACE_SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
ElementTree.register_namespace("", NAMESPACE_SITEMAP)


def sitemap_xml(request):
    """Genera URLs públicas desde la base de datos, nunca borradores o cuentas."""
    root = ElementTree.Element(f"{{{NAMESPACE_SITEMAP}}}urlset")
    urls = [
        (reverse("noticias:inicio"), None),
        (reverse("noticias:mods"), None),
        (reverse("noticias:historias"), None),
        (reverse("noticias:creadores"), None),
    ]
    articulos_sitemap = articulos_publicados().only("slug", "published_at")
    mods_sitemap = (
        mods_publicados()
        .select_related(None)
        .only("slug", "published_at")
    )
    urls.extend(
        (item.get_absolute_url(), item.published_at)
        for item in articulos_sitemap
    )
    urls.extend(
        (item.get_absolute_url(), item.published_at)
        for item in mods_sitemap
    )

    for path, lastmod in urls:
        entry = ElementTree.SubElement(root, f"{{{NAMESPACE_SITEMAP}}}url")
        ElementTree.SubElement(entry, f"{{{NAMESPACE_SITEMAP}}}loc").text = (
            request.build_absolute_uri(path)
        )
        if lastmod:
            ElementTree.SubElement(
                entry, f"{{{NAMESPACE_SITEMAP}}}lastmod",
            ).text = lastmod.isoformat()

    contenido = ElementTree.tostring(root, encoding="utf-8", xml_declaration=True)
    return HttpResponse(contenido, content_type="application/xml; charset=utf-8")


def robots_txt(request):
    """Permite rastrear páginas públicas y declara las rutas privadas y el sitemap."""
    sitemap_url = request.build_absolute_uri(reverse("noticias:sitemap"))
    contenido = "\n".join((
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /api/",
        "Disallow: /avisar/",
        "Disallow: /cuenta/",
        "Disallow: /i18n/",
        "Disallow: /idioma/",
        "Disallow: /mi-espacio/",
        f"Sitemap: {sitemap_url}",
        "",
    ))
    return HttpResponse(contenido, content_type="text/plain; charset=utf-8")
