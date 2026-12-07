from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "ModNoticias_codigo_entrega.zip"
TOP_DIRS = (
    "config", "datos", "locale", "noticias", "scripts", "static", "templates",
)
ROOT_FILES = (
    ".gitignore",
    "README.md",
    "manage.py",
    "requirements.txt",
    "requirements-postgresql.txt",
    "migrar_a_postgresql.py",
    "GUIA_USUARIO.md",
    "GUIA_EDITORIAL.md",
    "GUIA_PROYECTO.md",
)
SKIP_DIRS = {
    ".git", "__pycache__", ".venv", "venv", "node_modules", "staticfiles",
    "tmp", "output", "documentos_memoria",
}
SKIP_FILES = {"db.sqlite3", ".DS_Store", "Thumbs.db"}

included = []
for directory in TOP_DIRS:
    base = ROOT / directory
    for path in base.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in relative.parts):
            continue
        if (
            path.name in SKIP_FILES
            or path.name.startswith(".env")
            or path.suffix.lower() in {".pyc", ".pyo", ".sqlite3", ".db", ".pem", ".key"}
        ):
            continue
        included.append(path)

for name in ROOT_FILES:
    path = ROOT / name
    if path.is_file():
        included.append(path)

if not included:
    raise RuntimeError("No se encontraron archivos de proyecto para incluir.")

with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
    for path in sorted(set(included)):
        relative = path.relative_to(ROOT).as_posix()
        archive.write(path, f"ModNoticias/{relative}")

with ZipFile(OUTPUT, "r") as archive:
    names = archive.namelist()
    if any(
        "/.git/" in f"/{name}"
        or "__pycache__" in name
        or name.endswith((".pyc", ".pyo", ".sqlite3", ".db", ".pem", ".key"))
        or Path(name).name.startswith(".env")
        for name in names
    ):
        raise RuntimeError("El ZIP contiene cachés, base local o archivos privados.")
    print(f"Archivo: {OUTPUT}")
    print(f"Ficheros: {len(names)}")
    print(f"Tamaño comprimido: {OUTPUT.stat().st_size:,} bytes")
