# Publicar ModNoticias en Alwaysdata

Esta guía prepara el despliegue de ModNoticias con Python WSGI, PostgreSQL y
HTTPS en Alwaysdata. La aplicación sirve los archivos estáticos con WhiteNoise;
no necesita Docker ni un servicio adicional para CSS, JavaScript o imágenes.

## 1. Crear la base de datos

En el panel de Alwaysdata, abre **Databases → PostgreSQL** y crea una base y un
usuario con permisos de lectura y escritura. Anota el nombre, el usuario, la
contraseña y el host que muestra el panel. El host suele tener esta forma:
`postgresql-NOMBRE_DE_CUENTA.alwaysdata.net`; el puerto normal es `5432`.

## 2. Subir el código

Activa el acceso SSH de la cuenta y conéctate. El repositorio es público, así que
puedes clonarlo sin configurar una contraseña de GitHub:

```bash
mkdir -p ~/www
cd ~/www
git clone https://github.com/Adfear/ModNoticias.git modnoticias
cd ~/www/modnoticias
```

En Alwaysdata, selecciona Python 3.14 para la cuenta o para el sitio. Django 5.2
requiere una versión compatible; Alwaysdata ofrece Python 3.14 y Django 5.2.18
la admite.

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## 3. Configurar el sitio WSGI

En **Web → Sites → Add a site**, elige **Python WSGI**. Configura:

- **Application path:** `/home/USUARIO/www/modnoticias/config/wsgi.py`
- **Working directory:** `/home/USUARIO/www/modnoticias`
- **Python version:** la misma versión elegida para el entorno virtual.
- **Virtualenv directory:** `/home/USUARIO/www/modnoticias/.venv`
- **Address:** el subdominio `USUARIO.alwaysdata.net` o el dominio que vayas a
  usar. Añade cada variante que quieras servir desde **Web → Sites**.

Sustituye `USUARIO` y el dominio por los valores reales de tu cuenta. En las
variables del sitio, define:

| Variable | Valor |
| --- | --- |
| `DJANGO_DEBUG` | `0` |
| `DJANGO_SECRET_KEY` | Una clave aleatoria privada, distinta de la local. |
| `DJANGO_ALLOWED_HOSTS` | El dominio sin `https://`, por ejemplo `usuario.alwaysdata.net`. |
| `MODNOTICIAS_BD` | `postgresql` |
| `POSTGRES_DB` | Nombre de la base creada en el panel. |
| `POSTGRES_USER` | Usuario de la base. |
| `POSTGRES_PASSWORD` | Contraseña de ese usuario. |
| `POSTGRES_HOST` | Host PostgreSQL mostrado por Alwaysdata. |
| `POSTGRES_PORT` | `5432`, salvo que el panel indique otro. |
| `MODNOTICIAS_PRIVACY_CONTACT` | Correo supervisado para consultas de privacidad. |

Genera la clave de Django por SSH con:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(64))'
```

Cópiala directamente en la variable `DJANGO_SECRET_KEY` del panel. No la
guardes en el repositorio ni en esta guía. El sitio usa el encabezado HTTPS que
Alwaysdata añade en su proxy y fuerza HTTPS cuando `DJANGO_DEBUG=0`.

Para recuperar contraseñas desde el sitio publicado, configura también los
valores SMTP que te facilite tu proveedor de correo:

| Variable | Uso |
| --- | --- |
| `DJANGO_EMAIL_HOST` | Servidor SMTP. |
| `DJANGO_EMAIL_PORT` | Puerto SMTP. |
| `DJANGO_EMAIL_USER` | Usuario SMTP. |
| `DJANGO_EMAIL_PASSWORD` | Contraseña SMTP. |
| `DJANGO_EMAIL_USE_TLS` | `1` si el proveedor requiere STARTTLS; en otro caso `0`. |
| `DJANGO_EMAIL_USE_SSL` | `1` si requiere SSL implícito; en otro caso `0`. |
| `DJANGO_DEFAULT_FROM_EMAIL` | Remitente válido, por ejemplo `ModNoticias <web@tudominio.es>`. |

No actives TLS y SSL a la vez. Si aún no tienes SMTP, la web puede publicarse,
pero la recuperación de contraseñas no enviará correos.

## 4. Crear tablas y archivos estáticos

Desde la carpeta del proyecto, con la configuración de PostgreSQL disponible en
la terminal SSH:

```bash
.venv/bin/python manage.py migrate
.venv/bin/python manage.py collectstatic --noinput
.venv/bin/python manage.py check --deploy
```

WhiteNoise sirve los archivos reunidos en `staticfiles/`; cada vez que cambies
CSS, JavaScript, imágenes o recursos estáticos, ejecuta `collectstatic` y
reinicia el sitio WSGI.

## 5. Elegir qué datos publicar

Hay dos opciones para la base remota:

1. **Empezar limpia:** aplica las migraciones, importa los datos de demostración
   con `python manage.py importar_contenido` y crea el administrador con
   `python manage.py createsuperuser`.
2. **Llevar tu base local:** exporta PostgreSQL en tu ordenador e impórtalo en la
   base remota vacía. Esto puede transferir cuentas, correos, bibliotecas y
   propuestas además de las fichas; revisa esos datos antes de enviarlos y no
   subas el volcado a GitHub. No importes también el contenido de demostración.

Si eliges la segunda opción, conserva una copia local segura y comprueba el
catálogo y el acceso al admin después de restaurar. La contraseña PostgreSQL de
Alwaysdata no se incluye en el volcado ni debe pegarse en el chat.

## 6. Comprobar la web

Tras guardar las variables, reinicia el sitio desde **Web → Sites** y abre el
dominio HTTPS. Revisa la portada, varias fichas, el cambio de idioma, el admin,
la búsqueda, los archivos `/robots.txt` y `/sitemap.xml`, y que CSS e imágenes
carguen. Si la página muestra un error 500, consulta los logs uWSGI en el panel
de Alwaysdata; el traceback suele indicar la variable o dependencia que falta.

## Referencias

- [Configuración oficial de Python WSGI en Alwaysdata](https://help.alwaysdata.com/en/docs/web-hosting/languages/python/configuration/)
- [Bases PostgreSQL en Alwaysdata](https://help.alwaysdata.com/en/docs/web-hosting/databases/postgresql/)
- [Añadir un sitio en Alwaysdata](https://help.alwaysdata.com/en/docs/web-hosting/sites/add-a-site/)
- [WhiteNoise con Django](https://whitenoise.readthedocs.io/en/stable/django.html)
