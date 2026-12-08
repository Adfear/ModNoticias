# Guía editorial de ModNoticias

Este manual explica cómo gestionar fichas, traducirlas, revisarlas y publicarlas
desde el panel de Django.

Los comandos de Django de esta guía requieren que PostgreSQL esté configurado
en la misma terminal. Consulta el [inicio rápido](README.md#inicio-rápido-en-windows)
si necesitas preparar el entorno. Las variables configuradas con `$env:` no
pasan a una ventana nueva de PowerShell.

## 1. Entrar al panel

1. Arranca la web local, si todavía no está funcionando:

   ```powershell
   python manage.py runserver 8002
   ```

2. Abre `http://127.0.0.1:8002/admin/` (usa el puerto en el que esté corriendo
   el proyecto).
3. Inicia sesión con la cuenta de redacción autorizada.

El panel se organiza por tipos de contenido. Las fichas de **Artículos** y
**Mods** tienen vista previa en tres idiomas. Las **Propuestas de mods** son
privadas y se revisan antes de crear una ficha pública.

## 2. Orden recomendado de trabajo

Para publicar un mod nuevo, crea primero los datos relacionados y después la
ficha:

1. **Videojuegos:** crea el juego o confirma que ya existe. Completa el nombre
   en español; los campos English y Galego son opcionales, pero recomendados.
2. **Creadores:** crea o selecciona el equipo. Completa nombre, descripción,
   sitio web y, si se usa, siglas y color de tarjeta. La descripción española
   debe existir para que el perfil aparezca en la página pública de creadores.
3. **Mod:** crea la ficha, añade contenido, imágenes, enlaces e idiomas, y
   publícala cuando esté revisada.

Para publicar un artículo solo necesitas crear su ficha. Puedes relacionar mods
desde el campo **Mods relacionados**.

## 3. Crear o editar un mod

En la lista de Mods, pulsa **Añadir mod** o abre una ficha existente. Rellena los
apartados:

### Ficha compartida

- **Identificador para la URL:** se propone a partir del título. Debe ser único;
  la dirección pública queda como `/mods/identificador/`.
- **Videojuego** y **Creador:** elige registros ya creados.
- **Imagen:** ruta dentro de `static/` o URL de imagen accesible.
- **Fuente**: enlace de la página original del mod.
- **Enlace adicional** y su etiqueta: opcionales.
- **Fecha de publicación:** sirve para ordenar las publicaciones recientes de la
  portada. Comprueba la fecha si quieres controlar ese orden.
- **Visible:** debe estar activado para que la ficha se muestre al público.
- **Destacado en portada:** además de ser publicación reciente, incluye el mod
  en la cuadrícula de mods destacados.
- **Orden:** desempata el orden de algunos listados.

### Español

Completa título, tipo, género, resumen, descripción, versión, plataforma,
instalación y nota de instalación. Escribe cada paso de instalación en una línea
distinta. Añade el texto alternativo de la imagen y su crédito.

### English y Galego

Abre los bloques plegables y traduce los campos correspondientes. La ficha sigue
siendo un único registro: las traducciones viven dentro de la propia ficha. Si
dejas un campo vacío, se muestra su valor español como alternativa.

## 4. Crear o editar un artículo

En **Artículos**, pulsa **Añadir artículo** o edita uno existente.

1. En **Español**, completa título, categoría, entradilla, texto y firma.
   Separa los párrafos del texto con una línea vacía.
2. Revisa el identificador de URL, que debe ser único.
3. Añade la fuente original, imagen, texto alternativo y crédito. La fuente es
   opcional en el formulario, pero el diagnóstico avisará si se publica vacía.
4. Indica minutos de lectura y selecciona los mods relacionados si corresponde.
   Los mods publicados se mostrarán al final del artículo como enlaces a sus
   fichas; los que sigan ocultos no aparecerán al público.
5. Completa los bloques English y Galego.
6. Mantén el estado en **Borrador** mientras editas. Al elegir **Publicado**,
   Django añade la fecha actual si no había una.
7. **Primera plana** queda como marca editorial; el carrusel de publicaciones
   de portada se ordena por fecha y no depende de esa casilla.
8. Las fichas visibles y los artículos publicados aparecen automáticamente en
   el RSS y el sitemap. Si un mod deja de estar visible o un artículo se archiva,
   se excluye de ambos.

Los artículos archivados y borradores no aparecen en el catálogo público.

## 5. Revisar y publicar

Antes de publicar una ficha:

1. Guarda los cambios en el formulario.
2. Revisa el indicador de traducciones en la lista y en la ficha.
3. Abre las vistas previas **ES**, **EN** y **GL**. La vista previa es privada y
   no cambia el estado de publicación.
4. Comprueba los enlaces originales, la imagen, su crédito y el texto
   alternativo.
5. Comprueba las instrucciones de instalación y los datos del juego.
6. En mods, activa **Visible**; en artículos, cambia el estado a **Publicado**.
7. Guarda de nuevo y comprueba la ficha en la web pública.

La portada enseña hasta cuatro publicaciones recientes, mezclando mods y
artículos por fecha. Los mods marcados como destacados también aparecen en la
cuadrícula específica de la portada.

## 6. Indicador y calidad de las traducciones

El indicador muestra para ES, EN y GL cuántos de los campos principales están
rellenos. Para artículos revisa título, categoría, entradilla, texto, firma y
texto alternativo cuando hay imagen. Para mods revisa título, tipo, género,
resumen, descripción, plataforma y texto alternativo cuando hay imagen.

El comando de diagnóstico también revisa campos requeridos, fuente original de
artículos, texto alternativo español e información básica del creador:

```powershell
python manage.py diagnostico_sitio
```

Los avisos incluyen un enlace local a la ficha que hay que corregir. Para que el
comando termine con error si queda algún aviso, ejecuta:

```powershell
python manage.py diagnostico_sitio --estricto
```

## 7. Revisar propuestas de la comunidad

1. Abre **Propuestas de mods** en el admin.
2. Ordena por fecha o filtra por estado pendiente.
3. Revisa el juego, el enlace original, el motivo y, si lo dejaron, el correo.
4. Comprueba la fuente antes de crear la ficha.
5. Si se acepta, crea el videojuego o creador que falte y redacta una ficha de
   mod nueva. La propuesta no se convierte en ficha automáticamente.
6. Actualiza el estado de la propuesta a **Revisada** o **Descartada** y guarda.

### Avisos de errores en fichas

Al final de las fichas públicas de mods y artículos aparece **Avisar de un
problema con esta ficha**. El lector elige el tipo de problema y describe qué
hay que corregir; dejar un correo es opcional. Los avisos se reciben en
**Avisos de fichas** dentro del admin. Revisa el contenido, cambia el estado a
**Revisado** o **Resuelto** y corrige la ficha si hace falta.

## 8. Imágenes, fuentes y atribuciones

Usa una imagen relacionada directamente con la ficha. Puedes indicar una ruta
local bajo `static/` o una URL. Escribe un texto alternativo breve que describa
lo que aparece, no el nombre del archivo. Añade el crédito y el enlace a la
fuente de la imagen cuando corresponda. Conserva siempre las condiciones de uso
de la fuente original.

No uses la URL de la ficha como crédito de una imagen si la imagen procede de
otra página. El enlace **Fuente** del mod debe llevar a la página original del
mod; en el artículo, a la fuente que se cita.

## 9. Cuentas y recuperación de contraseña

Las cuentas se registran desde la web. La biblioteca sincronizada se guarda con
la cuenta del visitante; no hace falta editarla desde el panel editorial. El
correo de recuperación lo actualiza la propia persona desde **Mi espacio**.

En desarrollo, los mensajes de recuperación se imprimen en la consola del
servidor. Para enviar correos reales hay que configurar SMTP antes de publicar.

## 10. Comandos de revisión y mantenimiento

Desde la carpeta del proyecto:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py diagnostico_sitio
python manage.py test noticias --noinput
```

Si se han cambiado los modelos, genera una migración y aplícala:

```powershell
python manage.py makemigrations
python manage.py migrate
```

El contenido de `datos/contenido_inicial.json` se importa con:

```powershell
python manage.py importar_contenido
```

El importador no duplica fichas existentes y completa únicamente los campos de
traducción vacíos. Úsalo solo para inicializar una base nueva de demostración;
no lo ejecutes contra una base con contenido editorial que quieras conservar.
No lo uses como sustituto de la edición en el admin.

## 11. Importar una base SQLite antigua a PostgreSQL en Alwaysdata

La aplicación utiliza PostgreSQL. Si necesitas importar una base SQLite antigua,
el archivo `migrar_a_postgresql.py` ejecuta la transferencia. El comando
`migrar_sqlite_a_postgresql` crea primero el esquema PostgreSQL, copia el
contenido editorial, las propuestas, los grupos y las cuentas, y compara los
recuentos al terminar. No elimina ni cambia `db.sqlite3`.

Antes de ejecutarlo:

1. En Alwaysdata, crea una base PostgreSQL y un usuario con permisos de lectura
   y escritura. Anota el nombre, usuario, contraseña, host y puerto que indica
   el panel.
2. Usa una base PostgreSQL vacía. El comando se detiene si ya hay fichas, cuentas
   o grupos en el destino para evitar mezclar o duplicar datos.
3. Sube el proyecto y la base `db.sqlite3` que quieras migrar. Ese archivo está
   excluido de Git y no se incluye automáticamente en los paquetes de código.
4. Configura Python en Alwaysdata, crea el entorno virtual e instala las
   dependencias del proyecto:

   ```bash
   python -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   ```

5. Desde SSH en la carpeta del proyecto, ejecuta:

   ```bash
   .venv/bin/python migrar_a_postgresql.py
   ```

   El asistente toma las variables `POSTGRES_*` disponibles. Si alguna falta,
   solicita ese dato durante la ejecución; la contraseña no se muestra ni se
   guarda en un archivo. También se puede indicar otra SQLite con `--sqlite
   /ruta/a/db.sqlite3`.

El asistente se conecta a PostgreSQL y no modifica la configuración ni inicia
servidores. La conexión debe usar el host
del panel de Alwaysdata (formato habitual `postgresql-[cuenta].alwaysdata.net`)
y el puerto que indique el panel, normalmente `5432`.

Después de la migración, define esas mismas variables (`MODNOTICIAS_BD`,
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` y
`POSTGRES_PORT`) en la configuración del sitio WSGI de Alwaysdata y reinícialo.
No ejecutes `importar_contenido` antes de migrar; el archivo de SQLite ya incluye
las fichas que se van a conservar. Mantén la copia SQLite hasta comprobar el
catálogo, iniciar sesión en el admin y verificar una biblioteca de usuario.

Si solo quieres crear el esquema vacío para una instalación nueva, usa
`python manage.py migrate` y después `python manage.py importar_contenido`; no
uses el asistente de traslado en ese caso.

## 12. Errores habituales

- **El mod no aparece:** comprueba que **Visible** esté activado y que se haya
  guardado.
- **El artículo no aparece:** comprueba que el estado sea **Publicado**.
- **El botón de vista previa no se ve:** guarda primero la ficha y asegúrate de
  que tu cuenta tiene permisos para verla.
- **Una traducción aparece en español:** ese campo traducido está vacío.
- **El diagnóstico señala una ficha:** abre el enlace del aviso, completa los
  campos y vuelve a ejecutar el comando.
- **No se envía un correo de recuperación:** en local mira la consola de Django;
  en una instalación pública revisa la configuración SMTP.
