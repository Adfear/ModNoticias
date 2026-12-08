"""Configuración de PostgreSQL, único motor de la aplicación."""
import os
from django.core.exceptions import ImproperlyConfigured


def configurar_base_datos(carpeta, entorno=None):
    entorno = os.environ if entorno is None else entorno
    motor = entorno.get("MODNOTICIAS_BD", "postgresql").strip().lower()

    if motor != "postgresql":
        raise ImproperlyConfigured(
            "ModNoticias usa PostgreSQL. Define MODNOTICIAS_BD=postgresql."
        )

    if not entorno.get("POSTGRES_DB") or not entorno.get("POSTGRES_USER"):
        raise ImproperlyConfigured(
            "Para PostgreSQL, define POSTGRES_DB y POSTGRES_USER. "
            "No se configura una base de datos SQLite automáticamente."
        )

    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": entorno["POSTGRES_DB"],
        "USER": entorno["POSTGRES_USER"],
        "PASSWORD": entorno.get("POSTGRES_PASSWORD", ""),
        "HOST": entorno.get("POSTGRES_HOST", "127.0.0.1"),
        "PORT": entorno.get("POSTGRES_PORT", "5432"),
        "OPTIONS": {"connect_timeout": 5},
    }
