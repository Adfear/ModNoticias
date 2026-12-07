"""Asistente de una ejecución para migrar SQLite a PostgreSQL."""

import getpass
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
os.environ["MODNOTICIAS_BD"] = "postgresql"


def pedir(variable, etiqueta, *, secreto=False, predeterminado=""):
    if os.environ.get(variable):
        return
    if predeterminado:
        os.environ[variable] = predeterminado
        return
    if not sys.stdin.isatty():
        raise RuntimeError(
            f"Falta {variable}. Configúrala en el entorno o ejecuta este archivo "
            "desde una terminal interactiva."
        )
    valor = getpass.getpass(f"{etiqueta}: ") if secreto else input(f"{etiqueta}: ")
    if not valor.strip():
        raise RuntimeError(f"{variable} no puede quedar vacío.")
    os.environ[variable] = valor if secreto else valor.strip()


def main():
    pedir("POSTGRES_DB", "Nombre de la base PostgreSQL")
    pedir("POSTGRES_USER", "Usuario PostgreSQL")
    pedir("POSTGRES_PASSWORD", "Contraseña PostgreSQL", secreto=True)
    pedir("POSTGRES_HOST", "Servidor PostgreSQL de Alwaysdata")
    pedir("POSTGRES_PORT", "Puerto PostgreSQL", predeterminado="5432")

    from django.core.management import execute_from_command_line

    execute_from_command_line([
        str(ROOT / "manage.py"),
        "migrar_sqlite_a_postgresql",
        *sys.argv[1:],
    ])


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        raise SystemExit(str(error)) from error
