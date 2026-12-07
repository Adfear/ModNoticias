from django.apps import AppConfig


class NoticiasConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "noticias"
    label = "news"  # Identificador de las migraciones y las tablas ya creadas.
    verbose_name = "Noticias y mods"
