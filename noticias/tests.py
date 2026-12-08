from io import StringIO
import json
from datetime import timedelta

from django.core.management import call_command
from django.core.management.base import CommandError
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from .models import Article, Mod
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from config.base_datos import configurar_base_datos


class PruebasVistasPublicas(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("importar_contenido", stdout=StringIO())

    def test_paginas_publicas_sin_javascript(self):
        pages = {
            "/": "Starfield se convierte", "/historias/": "Historias",
            "/historias/genesis/": "Starfield se convierte",
            "/mods/": "Star Wars Genesis", "/mods/genesis/": "Star Wars Genesis",
            "/colecciones/": "Mis colecciones", "/creadores/": "Age of the Ring Team",
        }
        for url, text in pages.items():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, text)
                self.assertContains(response, '<header class="masthead">', count=1)
                self.assertContains(response, '<footer class="site-footer"', count=1)
                self.assertNotContains(response, '{%')
                self.assertNotContains(response, '{{')
                self.assertContains(response, 'aria-current="page"', count=1)
                self.assertContains(response, '/static/estilos.css')
                self.assertContains(response, '/static/js/interfaz.js')

    def test_borradores_y_mods_ocultos_no_son_publicos(self):
        Article.objects.filter(slug="genesis").update(status=Article.Status.DRAFT)
        Mod.objects.filter(slug="genesis").update(published=False)
        self.assertEqual(self.client.get("/historias/genesis/").status_code, 404)
        self.assertEqual(self.client.get("/mods/genesis/").status_code, 404)
        payload = self.client.get("/api/biblioteca/?stories=genesis&mods=genesis").json()
        self.assertEqual(payload, {"mods": {}, "articles": {}})

    def test_identificador_inexistente_devuelve_404(self):
        self.assertEqual(self.client.get("/historias/no-existe/").status_code, 404)
        self.assertEqual(self.client.get("/mods/no-existe/").status_code, 404)

    def test_busqueda_y_categoria_en_base_de_datos(self):
        response = self.client.get("/mods/", {"q": "Starfield", "category": "RPG"})
        self.assertContains(response, "Star Wars Genesis")
        self.assertNotContains(response, "Godfather Reborn")
        response = self.client.get("/historias/", {"q": "sin-resultados-123"})
        self.assertContains(response, "No encontramos resultados")

    def test_archivos_paginados(self):
        Article.objects.bulk_create([
            Article(slug=f"extra-{index}", title=f"Extra {index}", category="Retro",
                    summary="Resumen", body="Texto", status=Article.Status.PUBLISHED)
            for index in range(15)
        ])
        response = self.client.get("/historias/")
        self.assertEqual(len(response.context["pagina"]), 12)
        self.assertTrue(response.context["pagina"].has_next())

    def test_catalogo_sin_consulta_por_tarjeta(self):
        original = Mod.objects.first()
        for index in range(10):
            original.pk = None
            original.slug = f"extra-{index}"
            original.save()
        with CaptureQueriesContext(connection) as queries:
            self.client.get("/mods/")
        # Categorías, recuento de paginación y catálogo con relaciones en un JOIN.
        self.assertEqual(len(queries), 3)

    def test_consultas_de_portada_limitadas(self):
        with CaptureQueriesContext(connection) as queries:
            self.client.get("/")
        self.assertEqual(len(queries), 3)

    def test_biblioteca_solo_devuelve_datos_solicitados(self):
        response = self.client.get("/api/biblioteca/?mods=genesis&stories=cities")
        self.assertEqual(set(response.json()["mods"]), {"genesis"})
        self.assertEqual(set(response.json()["articles"]), {"cities"})
        self.assertEqual(response.json()["mods"]["genesis"]["url"], "/mods/genesis/")

    def test_biblioteca_de_cuenta_requiere_sesion_y_filtra_ids(self):
        url = "/api/mi-biblioteca/"
        self.assertEqual(self.client.get(url).status_code, 302)
        usuario = get_user_model().objects.create_user("lector", password="una-clave-larga-123")
        self.client.force_login(usuario)
        juego = Mod.objects.get(slug="genesis").game.title
        payload = {
            "collections": [{
                "id": "mi-coleccion", "name": "Favoritos", "game": juego,
                "mods": ["genesis", "inexistente"],
            }],
            "favorites": ["genesis", "inexistente"],
            "stories": ["genesis", "inexistente"],
        }
        response = self.client.put(url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get(url).json(), {
            "collections": [{"id": "mi-coleccion", "name": "Favoritos", "game": juego, "mods": ["genesis"]}],
            "favorites": ["genesis"], "stories": ["genesis"],
        })

    def test_importacion_conserva_ediciones(self):
        Article.objects.filter(slug="genesis").update(title="Título editado")
        call_command("importar_contenido", stdout=StringIO())
        self.assertEqual(Article.objects.count(), 5)
        self.assertEqual(Mod.objects.count(), 4)
        self.assertEqual(Article.objects.get(slug="genesis").title, "Título editado")

    def test_texto_editorial_escapado(self):
        Article.objects.filter(slug="genesis").update(body='<script>alert("x")</script>')
        response = self.client.get("/historias/genesis/")
        self.assertNotContains(response, '<script>alert("x")</script>')
        self.assertContains(response, "&lt;script&gt;")

    def test_enlaces_antiguos_redirigidos(self):
        self.assertRedirects(self.client.get("/historia.html?id=genesis"), "/historias/genesis/")
        self.assertRedirects(self.client.get("/mod.html?id=genesis"), "/mods/genesis/")
        self.assertRedirects(self.client.get("/index.html"), "/")

    def test_enlace_antiguo_con_identificador_invalido_no_rompe(self):
        response = self.client.get("/historia.html?id=%3Cscript%3E")
        self.assertRedirects(response, "/historias/genesis/")

    def test_administracion_exige_identificacion(self):
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)

    def test_admin_abre_ficha_y_previsualiza_los_tres_idiomas(self):
        User = get_user_model()
        redactor = User.objects.create_superuser(
            username="redactor", email="redactor@example.test", password="una-clave-larga-123",
        )
        self.client.force_login(redactor)
        mod = Mod.objects.get(slug="genesis")

        ficha = self.client.get(reverse("admin:news_mod_change", args=[mod.pk]))
        self.assertEqual(ficha.status_code, 200)
        self.assertContains(ficha, "translation_status")

        url = reverse("admin:news_mod_preview", args=[mod.pk])
        for idioma in ("es", "en", "gl"):
            with self.subTest(idioma=idioma):
                vista = self.client.get(url, {"language": idioma})
                self.assertEqual(vista.status_code, 200)
                # Django normaliza fragmentos al usar assertContains(html=True),
                # así que comprobamos directamente el atributo del documento completo.
                self.assertIn(f'<html lang="{idioma}">', vista.content.decode())
                cache_control = vista["Cache-Control"]
                self.assertIn("private", cache_control)
                self.assertIn("no-store", cache_control)

    def test_pagina_inexistente_usa_el_error_404_de_la_web(self):
        respuesta = self.client.get("/ruta-que-no-existe/")
        self.assertEqual(respuesta.status_code, 404)
        self.assertContains(respuesta, "404", status_code=404)

    def test_imagen_godfather_guardada_localmente(self):
        mod = Mod.objects.get(slug="godfather-reborn")
        self.assertEqual(mod.url_imagen, "/static/assets/stories/godfather.png")
        self.assertContains(self.client.get(mod.get_absolute_url()), mod.url_imagen)

    def test_tarjetas_y_publicacion_enlazan_a_la_ficha_completa(self):
        portada = self.client.get("/")
        self.assertContains(portada, 'class="card-primary-link" href="/mods/genesis/"')
        enlaces_carrusel = portada.context["publicaciones"]
        self.assertEqual(len(enlaces_carrusel), 4)
        self.assertContains(portada, "data-publication-rotation")
        self.assertContains(portada, 'aria-roledescription="carrusel"')

        mods = self.client.get("/mods/")
        self.assertContains(mods, 'class="card-art" href="/mods/genesis/"')
        self.assertContains(mods, 'class="card-primary-link" href="/mods/genesis/"')

        historias = self.client.get("/historias/")
        self.assertContains(historias, 'class="card-art" href="/historias/genesis/"')
        self.assertContains(historias, 'class="card-primary-link" href="/historias/genesis/"')

        creadores = self.client.get("/creadores/")
        self.assertContains(creadores, 'class="card-primary-link" href="https://ageofthering.net/"')

    def test_carrusel_ordena_juntos_mods_y_articulos_por_fecha(self):
        ahora = timezone.now()
        Mod.objects.update(published_at=ahora)
        articulo = Article.objects.get(slug="genesis")
        articulo.published_at = ahora + timedelta(seconds=1)
        articulo.save(update_fields=["published_at"])

        contenido = self.client.get("/").content.decode()
        articulo_destacado = 'class="publication-primary-link" href="/historias/genesis/"'
        primer_mod = 'class="publication-primary-link" href="/mods/'
        self.assertIn(articulo_destacado, contenido)
        self.assertLess(contenido.index(articulo_destacado), contenido.index(primer_mod))


class PruebasConfiguracionBaseDatos(SimpleTestCase):
    def test_comando_de_migracion_se_detiene_si_el_destino_no_es_postgresql(self):
        with self.assertRaisesMessage(CommandError, "La base activa no es PostgreSQL"):
            call_command("migrar_sqlite_a_postgresql", stdout=StringIO())

    def test_postgresql_es_el_motor_por_defecto(self):
        configuracion = configurar_base_datos(Path("proyecto"), {
            "POSTGRES_DB": "modnoticias", "POSTGRES_USER": "modnoticias",
        })
        self.assertEqual(configuracion["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(configuracion["NAME"], "modnoticias")

    def test_postgresql_acepta_configuracion_explicita(self):
        configuracion = configurar_base_datos(Path("proyecto"), {
            "MODNOTICIAS_BD": "postgresql", "POSTGRES_DB": "modnoticias",
            "POSTGRES_USER": "modnoticias", "POSTGRES_PASSWORD": "solo-prueba",
        })
        self.assertEqual(configuracion["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(configuracion["HOST"], "127.0.0.1")
        self.assertEqual(configuracion["NAME"], "modnoticias")

    def test_motor_incorrecto_devuelve_error(self):
        with self.assertRaises(ImproperlyConfigured):
            configurar_base_datos(Path("proyecto"), {"MODNOTICIAS_BD": "sqlite"})

    def test_postgresql_requiere_base_y_usuario(self):
        with self.assertRaises(ImproperlyConfigured):
            configurar_base_datos(Path("proyecto"), {"MODNOTICIAS_BD": "postgresql"})
