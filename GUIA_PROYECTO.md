# Guía de ModNoticias

Esta guía explica qué hace cada apartado y dónde se mantiene. La web usa Django
para las páginas y los datos; HTML y CSS presentan el contenido, y JavaScript
añade interacciones como el carrusel, el tema visual y la biblioteca.

## 1. Arrancar el proyecto

En Windows, abre PowerShell dentro de la carpeta del proyecto. La primera vez:

El comando `Read-Host -MaskInput` requiere PowerShell 7.1 o posterior.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# Configura tu base PostgreSQL en esta misma ventana.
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

La dirección local es `http://127.0.0.1:8002/`. Se puede cambiar `8002` por un
puerto libre. En otra ocasión no hace falta reinstalar las dependencias ni
volver a importar el contenido: configura otra vez las variables de PostgreSQL en la ventana de
PowerShell que vayas a usar y arranca el servidor. Las variables `$env:` duran
solo en esa ventana y Django no carga un archivo `.env`.

Para crear el usuario del panel:

```powershell
.venv\Scripts\python.exe manage.py createsuperuser
```

Después entra en `http://127.0.0.1:8002/admin/`. PostgreSQL es el único motor de
la aplicación. Las variables deben seguir configuradas en la misma terminal
desde la que se ejecuta Django. La comprobación debe mostrar
`django.db.backends.postgresql`. Importa el contenido de ejemplo solo en una
base nueva; no lo hagas en la base que ya contiene la web.

## 2. Páginas de la web

| Página | Dirección | Para qué sirve |
| --- | --- | --- |
| Portada | `/` | Presenta las cuatro publicaciones más recientes, mods destacados, historias, creadores y enlaces de apoyo. |
| RSS | `/feed.xml` | Entrega las últimas 30 historias y fichas publicadas a lectores de noticias. |
| Sitemap | `/sitemap.xml` | Enumera páginas públicas y fichas publicadas para buscadores. |
| Robots | `/robots.txt` | Da instrucciones de rastreo y enlaza el sitemap. |
| Catálogo de mods | `/mods/` | Busca, filtra por género o videojuego y pagina fichas de mods publicados. |
| Ficha de mod | `/mods/<slug>/` | Muestra descripción, juego, creador, instrucciones, imágenes, fuente original y mods relacionados. |
| Historias | `/historias/` | Archivo de artículos; comparte búsqueda, filtros y paginación con el catálogo. |
| Artículo | `/historias/<slug>/` | Lee una publicación y consulta su fuente y mods relacionados. |
| Creadores | `/creadores/` | Muestra perfiles editoriales de equipos y autores. |
| Privacidad y almacenamiento | `/privacidad/` | Explica las cookies técnicas, preferencias, almacenamiento local y datos de cuenta de esta versión. |
| Colecciones | `/colecciones/` | Permite guardar mods e historias en la biblioteca del navegador. |
| Proponer un mod | `/proponer-mod/` | Recibe sugerencias que quedan privadas hasta que alguien del equipo las revise. |
| Entrar y registrarse | `/cuenta/entrar/`, `/cuenta/registro/` | Crea una cuenta para sincronizar la biblioteca entre navegadores. |
| Espacio personal | `/mi-espacio/` | Muestra las colecciones y permite actualizar el correo de la cuenta. |

Las tarjetas enlazan a la ficha completa al pulsar sobre su superficie. Los
enlaces secundarios y botones conservan su acción propia.

### Carrusel de portada

La portada mezcla artículos y mods, los ordena por fecha de publicación y enseña
hasta cuatro. En escritorio se navega con los puntos; en móvil se puede deslizar
horizontalmente. Cambia automáticamente cada seis segundos, salvo que se pause,
que la pestaña esté oculta, que el cursor o el teclado estén sobre el carrusel o
que el sistema solicite movimiento reducido. El botón de pausa permite dejarlo
quieto. En móvil se ocultan las flechas y se conserva la navegación por puntos y
el gesto táctil.

El campo `Fecha de publicación` de una ficha determina este orden. En artículos
se completa al publicar desde el admin si aún estaba vacío; los mods tienen una
fecha propia. Cambiar la fecha de un mod permite corregir el orden de portada.

## 3. Panel editorial

El panel de `/admin/` permite crear y mantener videojuegos, creadores, mods,
artículos, propuestas recibidas, avisos de fichas y bibliotecas de cuentas. Para añadir una ficha:

1. Crea o selecciona el videojuego y el creador, si es un mod.
2. Crea el mod o artículo, completa el bloque **Español** y guarda.
3. Abre **English** y **Galego** para añadir las traducciones disponibles.
4. Añade la imagen, el texto alternativo, su atribución y la fuente original.
5. Revisa la ficha con los botones de vista previa en ES, EN y GL.
6. Publica cuando el contenido esté listo. Los borradores y mods ocultos no se
   muestran en las páginas públicas.

Las vistas previas no guardan el idioma elegido ni hacen pública la ficha. En la
lista del admin y en cada formulario aparece el estado de traducción. Los campos
traducibles vacíos muestran el texto español como alternativa.

Las propuestas recibidas están en **Propuestas de mods**. Revisarlas no las
publica automáticamente: un editor decide si crea una ficha a partir de ellas.
Los avisos enviados desde el final de las fichas aparecen en **Avisos de fichas**;
puedes revisar el contenido y actualizar su estado desde allí.

## 4. Idiomas

La interfaz y el contenido se ofrecen en español (`es`), inglés (`en`) y gallego
(`gl`). El selector de la cabecera guarda el idioma en una cookie. Cada ficha es
un único registro con campos compartidos y campos terminados en `_en` y `_gl`;
por ejemplo `title`, `title_en` y `title_gl`. Las imágenes, las fuentes y las
relaciones se mantienen una sola vez.

Al crear contenido nuevo, escribe primero el español y luego sus traducciones
en sus secciones del formulario. Si falta una traducción, se usa el valor en
español. El estado se puede comprobar en el panel y con:

```powershell
python manage.py diagnostico_sitio
```

Las traducciones de la interfaz están en `locale/`; las traducciones del
contenido de muestra están en `noticias/translations.py` y
`noticias/translations_gl.py`. El comando `importar_contenido` completa campos
vacíos y conserva las modificaciones editoriales existentes.

## 5. Cuentas y biblioteca

Sin cuenta, colecciones, favoritos e historias guardadas viven en el
`localStorage` del navegador. Crear una cuenta permite sincronizar esa biblioteca
con el servidor; al primer inicio de sesión se importan los guardados locales.
La API pública `/api/biblioteca/` entrega solo los metadatos de los elementos
solicitados. `/api/mi-biblioteca/` requiere sesión y sirve para leer o guardar la
biblioteca de esa cuenta.

El sistema limita y valida los identificadores recibidos y descarta mods o
artículos que ya no estén publicados. Las contraseñas las gestiona el sistema de
autenticación de Django; nunca se guardan en la biblioteca.
Al sincronizar, acepta el nombre de un videojuego en cualquiera de los tres
idiomas y lo devuelve según el idioma activo de la web.

En `/colecciones/`, los visitantes pueden descargar la biblioteca como JSON e
importar una copia anterior. La importación tiene un tamaño máximo de 2 MB,
valida el formato y combina los datos existentes. El archivo incluye colecciones,
mods favoritos e historias guardadas; no contiene credenciales ni datos de la
cuenta. Las colecciones se limitan a 100 y los elementos de cada tipo a 500.

## 6. Avisos y errores

`python manage.py diagnostico_sitio` revisa aspectos editoriales y devuelve
avisos con enlaces para localizar las fichas que necesitan atención.

Las páginas 400, 403, 404 y 500 tienen plantillas propias en
`templates/noticias/errores/`. La ruta no encontrada cae en la página 404
personalizada incluso durante el desarrollo local. Con `DEBUG=1`, Django sigue
mostrando el detalle técnico de errores inesperados para poder corregirlos; en
modo de publicación se presenta la página 500.

## 7. Interfaz y recursos

- `templates/noticias/`: páginas completas.
- `templates/noticias/componentes/`: cabecera, pie, tarjetas, publicación y
  elementos compartidos, incluido el control de compartir y la tarjeta de mod
  relacionado en artículos.
- `static/estilos.css`: tema claro/oscuro, diseño adaptable y estilos por sección.
- `templates/noticias/base.html`: metadatos de página y tarjetas Open Graph para
  que las fichas y artículos compartidos generen una vista previa con título,
  resumen e imagen.
- `static/js/interfaz.js`: menú accesible, tema, carrusel, compartir fichas y
  artículos, impresión de fichas, instalación y registro del service worker.
- `static/js/biblioteca.js`: colecciones, favoritos e integración con las API.
- `static/js/`: otros comportamientos de interfaz.
- `static/assets/`: imágenes, iconos, logotipo y recursos del diseño.
- `static/service-worker.js`: caché de recursos estáticos para la instalación
  como aplicación web y alternativa offline pública. Las páginas dinámicas y
  privadas no se guardan; cuando se actualicen CSS o JavaScript, actualiza
  también las versiones de caché y de recursos aquí.
- `noticias/feeds.py` y `noticias/sitemaps.py`: publicación RSS, sitemap y
  reglas de rastreo generados a partir de contenido visible.

El texto alternativo describe la imagen para lectores de pantalla. La atribución
y la URL de crédito deben conservarse cuando la imagen pertenezca a otra fuente.
Las imágenes pueden ser una ruta bajo `static/` o una URL HTTPS externa.

## 8. Código y datos

| Archivo o carpeta | Responsabilidad |
| --- | --- |
| `manage.py` | Comandos de Django y servidor local. |
| `config/settings.py` | Aplicaciones, idioma, seguridad y contacto de privacidad por entorno. |
| `config/base_datos.py` | Configuración obligatoria de PostgreSQL. |
| `config/urls.py` | Admin, idioma, rutas principales y página 404. |
| `noticias/models.py` | Artículos, mods, autores, juegos, propuestas, avisos y biblioteca. |
| `noticias/http_views/public.py` | Portada, catálogos, fichas, propuestas y avisos. |
| `noticias/http_views/accounts.py` | Registro, acceso y espacio personal. |
| `noticias/http_views/library.py` | API pública y biblioteca sincronizada. |
| `noticias/http_views/system.py` | Compatibilidad de rutas antiguas y archivos PWA. |
| `noticias/views.py` | Fachada que conserva los nombres usados por las rutas existentes. |
| `noticias/selectors.py` | Consultas de contenido visible y selección de mods relacionados. |
| `noticias/forms.py` | Formularios de cuenta, propuestas y avisos de ficha. |
| `noticias/admin.py` | Panel editorial, indicadores, avisos y vista previa. |
| `noticias/errores.py` | Respuestas de error personalizadas. |
| `noticias/management/commands/` | Importación y diagnóstico editorial. |
| `noticias/migrations/` | Cambios reproducibles del esquema de base de datos. |
| `noticias/tests.py` | Pruebas de rutas, cuentas, admin, datos y configuración. |
| `datos/contenido_inicial.json` | Contenido de demostración importado a PostgreSQL. |

Las rutas antiguas `.html` redirigen a las fichas actuales para que los enlaces
guardados sigan funcionando.

## 9. Comprobar cambios

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py diagnostico_sitio
python manage.py test noticias --noinput
node --check static/js/interfaz.js
node --check static/js/biblioteca.js
```

Estos comandos necesitan las variables de PostgreSQL configuradas en la misma
terminal. Ejecutar `importar_contenido` solo es necesario para cargar los datos
de demostración en una base nueva; no lo ejecutes sobre una base que ya tenga el
contenido que quieres conservar.

Las pruebas de Django crean una base de datos temporal de PostgreSQL. El usuario
de conexión necesita permisos para crear bases de prueba. Comprueba el motor en
la terminal antes de ejecutarlas.

## 10. Configuración para publicar

La configuración predeterminada es para desarrollo local. Antes de publicar,
configura `DJANGO_DEBUG=0`, una clave `DJANGO_SECRET_KEY` privada,
`DJANGO_ALLOWED_HOSTS`, HTTPS, un servidor de aplicación y el correo SMTP para
recuperar contraseñas. Ejecuta `collectstatic` y aplica las migraciones en la
base elegida. No uses `runserver` como servidor público.

Configura también `MODNOTICIAS_PRIVACY_CONTACT` con un correo supervisado. La
página `/privacidad/` resume el comportamiento de esta versión, pero antes de
publicar hay que identificar al responsable del tratamiento y facilitar un
canal real para ejercer solicitudes de privacidad.

PostgreSQL es obligatorio en local y en el alojamiento. `requirements.txt`
instala Django y el controlador `psycopg`. Define las variables
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` y
`POSTGRES_PORT`; `MODNOTICIAS_BD` tiene PostgreSQL como valor predeterminado.
Por ejemplo, en PowerShell, define las variables para la sesión actual y luego
aplica las migraciones:

```powershell
$env:MODNOTICIAS_BD = "postgresql"
$env:POSTGRES_DB = "modNoticias"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_HOST = "127.0.0.1"
$env:POSTGRES_PORT = "5432"
$env:POSTGRES_PASSWORD = Read-Host "Contraseña de PostgreSQL" -MaskInput
python manage.py migrate
# Solo en una base PostgreSQL nueva y vacía para cargar datos de demostración.
python manage.py importar_contenido
```

Usa una base y un usuario de PostgreSQL creados para este proyecto. La aplicación
no crea ni selecciona una base SQLite como alternativa si faltan variables: se
detiene y muestra un error de configuración.
