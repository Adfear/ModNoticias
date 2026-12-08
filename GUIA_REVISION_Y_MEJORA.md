# Guía para revisar y mejorar ModNoticias

Esta guía es para recorrer el código con calma, entender cómo se conectan sus partes y decidir mejoras sin poner en riesgo los datos de la aplicación.

## 1. Antes de tocar el proyecto

El servidor visible en `http://127.0.0.1:8002/` siguió mostrando la portada y las fichas después de retirar el archivo local `db.sqlite3`. El proyecto se ha configurado para usar PostgreSQL como único motor de ejecución.

Las variables del proceso del servidor no pasan automáticamente a una ventana nueva de PowerShell, y `settings.py` no carga archivos `.env` por sí solo. Una consola nueva debe recibir las variables `POSTGRES_*`; si faltan, Django debe detenerse con un error claro, no crear una SQLite vacía.

**Antes de ejecutar cualquier comando que consulte o modifique la base**, comprueba en la misma terminal desde la que vas a trabajar:

```powershell
$env:MODNOTICIAS_BD
python manage.py shell -c "from django.conf import settings; print(settings.DATABASES['default']['ENGINE'])"
```

El resultado debe ser `django.db.backends.postgresql`. Si la comprobación falla porque faltan variables, configura la conexión antes de ejecutar `migrate`, `importar_contenido`, `createsuperuser` u operaciones de administración. La copia local SQLite ya no está en el proyecto.

No escribas contraseñas en esta guía, en el código ni en GitHub. Configura las variables de conexión en la terminal o en el proveedor de alojamiento.

## 2. Qué hace cada parte

ModNoticias es una aplicación Django. Una petición entra por una URL, una vista prepara la información, los modelos consultan la base de datos y una plantilla genera el HTML. CSS define la presentación; JavaScript implementa interacciones del navegador.

```mermaid
flowchart LR
    Browser[ navegador ] --> URL[noticias/urls.py]
    URL --> View[noticias/views.py y http_views/]
    View --> Selector[noticias/selectors.py]
    Selector --> Models[noticias/models.py]
    Models --> DB[(PostgreSQL)]
    View --> Template[templates/noticias/]
    Template --> Browser
    Browser --> Static[static/ CSS y JavaScript]
```

`noticias/views.py` conserva nombres de vista para las rutas y delega el trabajo en módulos especializados dentro de `noticias/http_views/`.

## 3. Mapa de lectura del repositorio

| Ruta | Qué revisar ahí |
| --- | --- |
| `config/settings.py` | Aplicaciones, middleware, idiomas, seguridad y configuración de correo. |
| `config/urls.py` | Admin, internacionalización y controladores de error. |
| `config/base_datos.py` | Configuración obligatoria de PostgreSQL a partir del entorno. |
| `noticias/urls.py` | Direcciones públicas, cuentas, API, RSS y PWA. |
| `noticias/models.py` | Esquema de datos, relaciones y campos traducibles. |
| `noticias/http_views/public.py` | Portada, catálogo, fichas, propuestas y avisos. |
| `noticias/http_views/accounts.py` | Registro, acceso, salida y espacio personal. |
| `noticias/http_views/library.py` | Lectura y sincronización de bibliotecas. |
| `noticias/http_views/system.py` | Rutas antiguas, manifiesto y service worker. |
| `noticias/selectors.py` | Consultas reutilizables y selección de contenido publicado. |
| `noticias/forms.py` | Validación de formularios públicos y de cuenta. |
| `noticias/admin.py` | Gestión editorial, previsualizaciones e indicadores de traducción. |
| `noticias/errores.py`, `noticias/middleware.py` | Respuestas de error y comportamiento común de las peticiones. |
| `noticias/migrations/` | Historial versionado del esquema de la base de datos. |
| `noticias/management/commands/` | Importación de contenido, diagnóstico y migración de SQLite a PostgreSQL. |
| `templates/noticias/` | Páginas HTML y componentes reutilizables. |
| `static/estilos.css` | Diseño adaptable, temas y estilos. |
| `static/js/interfaz.js` | Menú, carrusel, tema, compartir, impresión y PWA. |
| `static/js/biblioteca.js` | Favoritos, colecciones y conexión con la API de biblioteca. |
| `locale/` | Traducciones de la interfaz; contiene los `.po` fuente y los `.mo` compilados. |
| `datos/contenido_inicial.json` | Contenido que se importa para crear una instalación de demostración. |
| `README.md` y `GUIA_*.md` | Instalación, uso, edición y arquitectura documentada. |

### Orden recomendado para aprender el código

1. `noticias/urls.py`: identifica qué función atiende cada dirección.
2. `noticias/http_views/public.py`: sigue la portada, el catálogo y las fichas.
3. `noticias/selectors.py`: mira qué datos se consultan y con qué filtros.
4. `noticias/models.py`: confirma qué entidades y relaciones hay en la base.
5. `templates/noticias/`: localiza cómo se representa esa información.
6. `static/estilos.css` y `static/js/`: revisa aspecto, interacción y móvil.
7. `noticias/tests.py` y `noticias/migrations/`: observa qué comportamientos y cambios de datos están cubiertos.

## 4. Seguir una función de principio a fin

Usa el catálogo como ejercicio. Abre `/mods/` y rastrea:

1. La ruta `mods/` en `noticias/urls.py`.
2. La vista `catalogo()` en `noticias/http_views/public.py`.
3. Los selectores y filtros que preparan fichas publicadas.
4. Los modelos `Mod`, `Game` y `Creator`.
5. La plantilla `templates/noticias/catalogo.html` y sus tarjetas.
6. Los estilos y el JavaScript que afectan a los filtros o al diseño móvil.

Repite el recorrido para una ficha (`/mods/<slug>/`), una historia (`/historias/<slug>/`) y la biblioteca (`/api/mi-biblioteca/`). Así podrás ver qué parte cambiar sin tener que modificar todo a la vez.

## 5. Estructura de datos

Los modelos son la definición del esquema. Las migraciones guardan su evolución y permiten que Django cree o actualice tablas de forma reproducible.

| Modelo | Función y relaciones principales |
| --- | --- |
| `Game` | Videojuegos y nombres traducidos. |
| `Creator` | Equipos o personas creadoras y sus perfiles. |
| `Mod` | Ficha del proyecto; enlaza con `Game` y `Creator`. |
| `Article` | Historia o publicación editorial; puede enlazar con varios mods. |
| `UserLibrary` | Biblioteca sincronizada; una por cuenta de Django. |
| `ModSuggestion` | Propuestas enviadas por visitantes, pendientes de revisión. |
| `ContentReport` | Avisos de errores o información desactualizada en fichas. |

`ContenidoConImagen` aporta campos compartidos de imagen a mods y artículos. Los campos con sufijo `_en` y `_gl` guardan traducciones del mismo registro; no se crean fichas separadas por idioma.

No edites a mano la base para cambiar el esquema. Cambia `models.py`, genera y revisa una migración, y aplica la migración en el motor correcto. No borres ni reordenes migraciones que ya se hayan aplicado en PostgreSQL.

## 6. Cómo revisar un cambio

Antes de editar, define el resultado observable. Por ejemplo: «Al filtrar por videojuego, solo aparecen mods publicados de ese juego y los filtros se conservan al paginar».

Para cada cambio, revisa:

- **Comportamiento:** ¿la ruta correcta responde y conserva los casos existentes?
- **Datos:** ¿se consultan solo registros publicados cuando corresponde?
- **Permisos:** ¿una cuenta puede acceder únicamente a su propia biblioteca?
- **Validación:** ¿los formularios y la API limitan entradas, longitudes e identificadores?
- **Errores:** ¿los estados 400, 403, 404 y 500 siguen mostrando páginas propias?
- **Idiomas:** ¿la interfaz y el contenido tienen fallback español razonable?
- **Interfaz:** ¿se puede usar con teclado, lector de pantalla y pantalla pequeña?
- **Fuentes e imágenes:** ¿se conservan enlaces, créditos y texto alternativo?
- **PWA:** ¿un cambio de CSS o JavaScript requiere actualizar la versión de caché del service worker?
- **Base de datos:** ¿el cambio requiere migración y se ha comprobado contra PostgreSQL?

## 7. Comprobaciones disponibles

Estos comandos están documentados para cuando el entorno PostgreSQL esté configurado. No los ejecutes desde una terminal sin verificar primero el motor.

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py diagnostico_sitio
python manage.py test noticias --noinput
node --check static/js/interfaz.js
node --check static/js/biblioteca.js
```

`check` valida la configuración Django; `makemigrations --check` detecta cambios de modelos sin migración; `diagnostico_sitio` busca problemas editoriales; las pruebas cubren rutas y funcionalidades; `node --check` comprueba sintaxis JavaScript. Revisa el resultado y los efectos sobre la base antes de aplicar cambios.

## 8. Prioridades para mejorar el proyecto

### Primero: entorno y datos

- Mantener sincronizados los nombres de variables de PostgreSQL en el código, el README y la configuración del alojamiento.
- Documentar la configuración sin valores secretos y conservar el error temprano cuando faltan variables.
- Preparar copias de seguridad verificables de PostgreSQL y ensayar la restauración antes de publicar.

### Después: calidad funcional

- Ampliar pruebas para permisos de biblioteca, validaciones de propuestas y avisos, traducciones incompletas y filtros con paginación.
- Añadir comprobaciones de accesibilidad y de interacción móvil al carrusel, formularios, menús y controles de fichas.
- Revisar el número de consultas de portada y catálogo; mantener `select_related`/`prefetch_related` donde eviten consultas repetidas.
- Revisar los mensajes de diagnóstico para que ayuden a encontrar y corregir problemas desde el admin.

### Antes de alojarlo públicamente

- Configurar `DJANGO_DEBUG=0`, una clave secreta privada, hosts permitidos, HTTPS y correo SMTP.
- Revisar permisos, sesiones, CSRF, límites contra abuso en formularios y registros de errores.
- Comprobar licencia, atribución y disponibilidad de cada imagen externa.
- Probar una copia restaurada de la base y los archivos estáticos en el entorno de alojamiento.

## 9. Flujo de trabajo seguro con Git

Haz una mejora cada vez y revisa exactamente qué vas a incluir antes del commit:

```powershell
git status --short
git diff
git diff --check
```

No uses `git add .` sin mirar antes la lista: comprueba que no aparezcan contraseñas, archivos `.env`, bases de datos, copias de seguridad, archivos temporales ni entregables personales. Para cada mejora, guarda un commit con un mensaje que describa el cambio.

## 10. Cómo saber que una revisión está terminada

- Puedes explicar la ruta desde la URL hasta la plantilla y la consulta de datos.
- Los cambios se limitan a los archivos necesarios.
- La configuración apunta al motor correcto antes de ejecutar comandos de Django.
- Las migraciones, comprobaciones y pruebas relevantes terminan sin errores.
- Has revisado la página en escritorio y móvil, en español y al menos otro idioma.
- `git diff` no contiene secretos ni archivos generados.
- El README describe los pasos reales para que otra persona pueda iniciar el proyecto.
