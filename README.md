# ModNoticias

Revista web sobre mods, proyectos y cultura de videojuegos. Está construida con
Python y Django, y guarda los datos localmente en SQLite por defecto.

## Funciones

- Catálogo con búsqueda por título, juego, género, creador y contenido de las
  historias, además de filtros por género y videojuego.
- Portada con carrusel táctil, fichas relacionadas, favoritos y colecciones.
- Biblioteca personal sincronizable con cuenta y copias JSON para importar o
  moverla entre dispositivos.
- Interfaz en español, inglés y gallego, RSS de publicaciones y sitemap público.
- Fichas y artículos con enlaces originales, opción de compartir e impresión a
  PDF desde el navegador.

## Inicio rápido en Windows

Desde esta carpeta, ejecuta en PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py importar_contenido
.venv\Scripts\python.exe manage.py runserver 8002
```

Abre [http://127.0.0.1:8002/](http://127.0.0.1:8002/). Si prefieres otro puerto,
cambia `8002`. Para entrar al panel editorial, crea un administrador con
`python manage.py createsuperuser` y abre `/admin/`.

## Guías

- [Guía de usuario](GUIA_USUARIO.md): navegación, catálogo, historias,
  colecciones, favoritos, cuenta e idiomas.
- [Guía editorial](GUIA_EDITORIAL.md): gestión del admin, creación de fichas,
  traducciones, revisión y publicación.
- [Guía técnica del proyecto](GUIA_PROYECTO.md): estructura, configuración,
  errores, datos y comprobaciones.

## Comprobación rápida

```powershell
python manage.py check
python manage.py diagnostico_sitio
python manage.py test noticias --noinput
```

## Crear el ZIP de entrega

El paquete incluye el código, las guías y los datos de ejemplo. Excluye la base
SQLite local, el historial Git, los archivos de entorno y los temporales. Para
regenerarlo:

```powershell
python scripts/crear_zip_entrega.py
```

## Migrar la SQLite a PostgreSQL

El comando `python migrar_a_postgresql.py` copia los datos de `db.sqlite3` a una
base PostgreSQL vacía, aplica las migraciones y valida los recuentos. Antes,
instala `requirements-postgresql.txt`, crea la base y el usuario en el proveedor,
y conserva una copia de `db.sqlite3`. El asistente pide las credenciales que no
estén ya definidas en el entorno. Consulta la sección de migración de la
[guía editorial](GUIA_EDITORIAL.md) antes de ejecutarlo en Alwaysdata.

Para publicar en internet hacen falta ajustes adicionales de seguridad, HTTPS,
servidor de correo y servidor de aplicación. La guía explica esa configuración.
