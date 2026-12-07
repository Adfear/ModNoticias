"""Rutas públicas, de cuenta y de API de ModNoticias."""

from django.contrib.auth import views as auth_views
from django.urls import path, re_path, reverse_lazy

from . import views
from .feeds import PublicacionesRecientesFeed
from .sitemaps import robots_txt, sitemap_xml

app_name = "noticias"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("feed.xml", PublicacionesRecientesFeed(), name="feed"),
    path("sitemap.xml", sitemap_xml, name="sitemap"),
    path("robots.txt", robots_txt, name="robots"),
    path("idioma/", views.cambiar_idioma, name="cambiar_idioma"),
    path("historias/", views.catalogo, {"tipo": "historias"}, name="historias"),
    path("historias/<slug:slug>/", views.detalle_articulo, name="articulo"),
    path("mods/", views.catalogo, {"tipo": "mods"}, name="mods"),
    path("mods/<slug:slug>/", views.detalle_mod, name="mod"),
    path("colecciones/", views.colecciones, name="colecciones"),
    path("mi-espacio/", views.mi_espacio, name="mi_espacio"),
    path("cuenta/registro/", views.registro, name="registro"),
    path("cuenta/entrar/", views.acceso, name="acceso"),
    path("cuenta/salir/", views.salir, name="salir"),
    path(
        "cuenta/recuperar/",
        auth_views.PasswordResetView.as_view(
            template_name="noticias/recuperar_contrasena.html",
            email_template_name="noticias/recuperar_contrasena_email.txt",
            subject_template_name="noticias/recuperar_contrasena_asunto.txt",
            success_url=reverse_lazy("noticias:recuperacion_enviada"),
        ),
        name="recuperar_contrasena",
    ),
    path(
        "cuenta/recuperar/enviado/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="noticias/recuperacion_enviada.html",
        ),
        name="recuperacion_enviada",
    ),
    path(
        "cuenta/restablecer/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="noticias/restablecer_contrasena.html",
            success_url=reverse_lazy("noticias:contrasena_actualizada"),
        ),
        name="restablecer_contrasena",
    ),
    path(
        "cuenta/restablecer/completado/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="noticias/contrasena_actualizada.html",
        ),
        name="contrasena_actualizada",
    ),
    path("creadores/", views.creadores, name="creadores"),
    path("proponer-mod/", views.proponer_mod, name="proponer_mod"),
    path("privacidad/", views.privacidad, name="privacidad"),
    path(
        "avisar/<str:tipo>/<slug:slug>/",
        views.reportar_ficha,
        name="reportar_ficha",
    ),
    path("api/biblioteca/", views.catalogo_biblioteca, name="catalogo_biblioteca"),
    path("api/mi-biblioteca/", views.biblioteca_cuenta, name="biblioteca_cuenta"),
    path("manifest.webmanifest", views.manifiesto, name="manifiesto"),
    path("service-worker.js", views.trabajador_servicio, name="trabajador_servicio"),
    re_path(
        r"^(?P<pagina>index|historias|historia|mods|mod|colecciones|creadores)\.html$",
        views.pagina_antigua,
    ),
]
