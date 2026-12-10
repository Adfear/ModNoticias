# ModNoticias

Revista web sobre mods, proyectos y cultura de videojuegos. Está construida con
Python y Django, y utiliza PostgreSQL como único motor de base de datos.

## Funciones

- Catálogo con búsqueda por título, juego, género, creador y contenido de las
  historias, además de filtros por género y videojuego.
- Portada con carrusel táctil, fichas relacionadas, favoritos y colecciones.
- Biblioteca personal sincronizable con cuenta y copias JSON para importar o
  moverla entre dispositivos.
- Interfaz en español, inglés y gallego, y RSS de publicaciones.
- Fichas y artículos con enlaces originales, opción de compartir e impresión a
  PDF desde el navegador.

## Inicio rápido en Windows

Desde esta carpeta, ejecuta en PowerShell:

El comando `Read-Host -MaskInput` usado para pedir la contraseña requiere
PowerShell 7.1 o posterior.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# Configura una base PostgreSQL creada previamente.
$env:MODNOTICIAS_BD = "postgresql"
$env:POSTGRES_DB = "modNoticias"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_HOST = "127.0.0.1"
$env:POSTGRES_PORT = "5432"
$env:POSTGRES_PASSWORD = Read-Host "Contraseña de PostgreSQL" -MaskInput

.venv\Scripts\python.exe manage.py shell -c "from django.conf import settings; print(settings.DATABASES['default']['ENGINE'])"
.venv\Scripts\python.exe manage.py migrate
# Solo en una base PostgreSQL nueva y vacía para cargar datos de demostración.
.venv\Scripts\python.exe manage.py importar_contenido
.venv\Scripts\python.exe manage.py runserver 8002
```

Usa en las variables los datos de tu propia instalación. Mantén todas las
variables en la misma ventana de PowerShell donde ejecutes Django. El comando de
comprobación debe mostrar `django.db.backends.postgresql`. Importa el contenido
de ejemplo solo en una base nueva; si ya contiene los datos de la web, omite ese
paso. Abre [http://127.0.0.1:8002/](http://127.0.0.1:8002/). Para entrar al
panel editorial, crea un administrador con
`.venv\Scripts\python.exe manage.py createsuperuser` y abre `/admin/`.

## Guías

- [Guía de usuario](GUIA_USUARIO.md): navegación, catálogo, historias,
  colecciones, favoritos, cuenta e idiomas.
- [Guía editorial](GUIA_EDITORIAL.md): gestión del admin, creación de fichas,
  traducciones, revisión y publicación.
- [Guía técnica del proyecto](GUIA_PROYECTO.md): estructura, configuración,
  errores, datos y comprobaciones.
- [Guía para revisar y mejorar el código](GUIA_REVISION_Y_MEJORA.md): mapa de
  lectura, flujo de datos, comprobaciones y prioridades de mejora.
- [Guía de publicación en Alwaysdata](GUIA_ALWAYSData.md): despliegue WSGI,
  PostgreSQL, HTTPS y archivos estáticos.

## Comprobación rápida

```powershell
python manage.py check
python manage.py diagnostico_sitio
python manage.py test noticias --noinput
```

Estos comandos también deben ejecutarse desde una terminal configurada para
PostgreSQL. Las pruebas de Django crean una base temporal, por lo que el usuario
de PostgreSQL necesita permiso para crear bases de datos.

## Importar una SQLite antigua a PostgreSQL

La aplicación inicialmente uso SQLite y se migró a PostgreSQL.
Dejo el script para quién lo quiera reutilizar. 

La aplicación solo utiliza PostgreSQL. Si necesitas recuperar una base SQLite
antigua, `python migrar_a_postgresql.py` copia sus datos a una base PostgreSQL
vacía, aplica las migraciones y valida los recuentos. Instala
`requirements.txt`, configura las variables `POSTGRES_*` y consulta la sección
de importación de bases antiguas en la [guía editorial](GUIA_EDITORIAL.md).

Para publicar en internet hacen falta ajustes adicionales de seguridad, HTTPS,
servidor de correo y servidor de aplicación. La guía explica esa configuración.
