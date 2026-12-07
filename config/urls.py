from django.contrib import admin
from django.urls import include, path, re_path

from noticias.views import cambiar_idioma
from noticias.errores import error_400, error_403, error_404, error_500

handler400 = error_400
handler403 = error_403
handler404 = error_404
handler500 = error_500

urlpatterns = [
    path("admin/", admin.site.urls),
    # Compatibilidad con plantillas antiguas que aún llaman a set_language.
    path("idioma/", cambiar_idioma, name="set_language"),
    path("i18n/", include("django.conf.urls.i18n")),
    path("", include("noticias.urls")),
    # Mantiene el diseño propio de 404 incluso durante el desarrollo local.
    re_path(r"^.*$", error_404),
]
