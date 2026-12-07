"""Selección explícita del motor. SQLite sigue siendo la opción de entrega."""
import os
from django.core.exceptions import ImproperlyConfigured


def configurar_base_datos(carpeta, entorno=None):
    entorno = os.environ if entorno is None else entorno
    motor = entorno.get("MODNOTICIAS_BD", "sqlite").strip().lower()

    if motor == "sqlite":
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": carpeta / "db.sqlite3"}

    if motor != "postgresql":
        raise ImproperlyConfigured("MODNOTICIAS_BD debe ser sqlite o postgresql.")

    if not entorno.get("POSTGRES_DB") or not entorno.get("POSTGRES_USER"):
        raise ImproperlyConfigured(
            "Para PostgreSQL, define POSTGRES_DB y POSTGRES_USER. "
            "Para volver a la entrega local, usa MODNOTICIAS_BD=sqlite."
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
