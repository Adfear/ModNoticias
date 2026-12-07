"""Copia la base SQLite local a una base PostgreSQL vacía."""

import os
import tempfile
from pathlib import Path

from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connections, transaction
from django.conf import settings
from django.db.migrations.executor import MigrationExecutor
from noticias.models import Article, Mod


ORIGEN = "migration_source"


class Command(BaseCommand):
    help = "Migra datos de db.sqlite3 a PostgreSQL sin modificar la base de origen."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sqlite",
            type=Path,
            default=settings.BASE_DIR / "db.sqlite3",
            help="Ruta de la base SQLite que contiene los datos que se van a conservar.",
        )

    def handle(self, *args, **options):
        if connections["default"].vendor != "postgresql":
            raise CommandError(
                "La base activa no es PostgreSQL. Define MODNOTICIAS_BD=postgresql "
                "y las variables POSTGRES_* antes de ejecutar este comando."
            )

        self._validar_credenciales()
        archivo_sqlite = options["sqlite"].expanduser().resolve()
        if not archivo_sqlite.is_file():
            raise CommandError(
                f"No se encontró la base SQLite: {archivo_sqlite}. "
                "Cópiala al servidor o indica su ruta con --sqlite."
            )

        self._conectar_origen(archivo_sqlite)
        origen = connections[ORIGEN]
        try:
            self._validar_origen_migrado(origen)
            cantidades_origen = self._contar_datos(ORIGEN)
            if (
                not cantidades_origen.get(Article._meta.label)
                and not cantidades_origen.get(Mod._meta.label)
            ):
                raise CommandError(
                    "La SQLite no contiene artículos ni mods. Importa o recupera "
                    "el contenido correcto antes de migrar."
                )

            with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as temporal:
                fixture = Path(temporal.name)

            try:
                self.stdout.write("Exportando fichas, propuestas, cuentas y bibliotecas…")
                call_command(
                    "dumpdata",
                    "news",
                    "auth.user",
                    "auth.group",
                    database=ORIGEN,
                    natural_foreign=True,
                    natural_primary=True,
                    indent=2,
                    output=str(fixture),
                    verbosity=0,
                )

                self.stdout.write("Aplicando las migraciones de Django en PostgreSQL…")
                call_command("migrate", database="default", interactive=False, verbosity=1)
                self._exigir_destino_vacio()

                self.stdout.write("Importando los datos en PostgreSQL…")
                with transaction.atomic(using="default"):
                    call_command("loaddata", str(fixture), database="default", verbosity=1)
                    self._verificar_importacion(cantidades_origen)
            finally:
                fixture.unlink(missing_ok=True)

            self.stdout.write(self.style.SUCCESS(
                "Migración terminada. SQLite no se ha modificado; conserva una "
                "copia hasta verificar la web y el acceso al admin."
            ))
        finally:
            origen.close()
            connections.databases.pop(ORIGEN, None)

    @staticmethod
    def _validar_credenciales():
        faltantes = [
            variable for variable in (
                "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD",
                "POSTGRES_HOST", "POSTGRES_PORT",
            )
            if not os.environ.get(variable)
        ]
        if faltantes:
            raise CommandError(
                "Faltan variables de conexión: " + ", ".join(faltantes) + "."
            )

    @staticmethod
    def _conectar_origen(archivo_sqlite):
        # Django normaliza TIME_ZONE y el resto de ajustes al construir el
        # ConnectionHandler. Este alias se añade después, así que copia los
        # valores normalizados y sustituye los específicos de SQLite.
        configuracion = connections.databases["default"].copy()
        configuracion.update({
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": str(archivo_sqlite),
            "USER": "",
            "PASSWORD": "",
            "HOST": "",
            "PORT": "",
            "OPTIONS": {"timeout": 20},
            "TIME_ZONE": settings.TIME_ZONE if settings.USE_TZ else None,
        })
        connections.databases[ORIGEN] = configuracion

    @staticmethod
    def _validar_origen_migrado(origen):
        executor = MigrationExecutor(origen)
        pendientes = executor.migration_plan(executor.loader.graph.leaf_nodes())
        if pendientes:
            raise CommandError(
                "La SQLite tiene migraciones pendientes. Actualízala primero con "
                "python manage.py migrate y vuelve a ejecutar este comando."
            )

    @staticmethod
    def _modelos_a_migrar():
        modelos = list(apps.get_app_config("news").get_models())
        modelos.extend((get_user_model(), Group))
        return modelos

    @classmethod
    def _contar_datos(cls, alias):
        return {
            modelo._meta.label: modelo._default_manager.using(alias).count()
            for modelo in cls._modelos_a_migrar()
        }

    def _exigir_destino_vacio(self):
        ocupadas = {
            etiqueta: cantidad
            for etiqueta, cantidad in self._contar_datos("default").items()
            if cantidad
        }
        if ocupadas:
            resumen = ", ".join(f"{nombre}: {total}" for nombre, total in ocupadas.items())
            raise CommandError(
                "PostgreSQL ya contiene datos de ModNoticias o cuentas "
                f"({resumen}). Por seguridad no se importó nada. Usa una base "
                "vacía para la primera migración."
            )

    def _verificar_importacion(self, cantidades_origen):
        cantidades_destino = self._contar_datos("default")
        diferencias = [
            f"{modelo}: SQLite={total}, PostgreSQL={cantidades_destino.get(modelo, 0)}"
            for modelo, total in cantidades_origen.items()
            if cantidades_destino.get(modelo, 0) != total
        ]
        if diferencias:
            raise CommandError(
                "La comprobación de recuentos encontró diferencias: "
                + "; ".join(diferencias)
            )
