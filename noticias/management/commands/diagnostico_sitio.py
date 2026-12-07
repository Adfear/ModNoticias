"""Lista avisos editoriales antes de publicar o entregar el proyecto."""

from django.core.management.base import BaseCommand, CommandError
from django.urls import reverse

from noticias.models import Article, Mod


IDIOMAS = (("en", "EN"), ("gl", "GL"))
ARTICULO_OBLIGATORIO = ("title", "category", "summary", "body", "byline")
MOD_OBLIGATORIO = ("title", "category", "genre", "summary", "description", "platform")


class Command(BaseCommand):
    help = "Revisa traducciones y datos editoriales y muestra avisos con enlaces al admin."

    def add_arguments(self, parser):
        parser.add_argument(
            "--estricto", action="store_true",
            help="Devuelve un código de error si encuentra algún aviso.",
        )

    def handle(self, *args, **options):
        avisos = []
        articulos = Article.objects.filter(status=Article.Status.PUBLISHED).order_by("slug")
        mods = Mod.objects.filter(published=True).select_related("creator").order_by("slug")

        for articulo in articulos:
            campos = ARTICULO_OBLIGATORIO + (("image_alt",) if articulo.image else ())
            admin_url = reverse("admin:news_article_change", args=(articulo.pk,))
            self._comprobar_traduccion(avisos, "artículo", articulo.slug, admin_url, articulo, campos)
            if not articulo.source:
                avisos.append(f"Artículo {articulo.slug}: falta la fuente original en el admin ({admin_url}).")
            if articulo.image and not articulo.image_alt:
                avisos.append(f"Artículo {articulo.slug}: la imagen no tiene texto alternativo en español ({admin_url}).")

        for mod in mods:
            campos = MOD_OBLIGATORIO + (("image_alt",) if mod.image else ())
            admin_url = reverse("admin:news_mod_change", args=(mod.pk,))
            self._comprobar_traduccion(avisos, "mod", mod.slug, admin_url, mod, campos)
            if mod.image and not mod.image_alt:
                avisos.append(f"Mod {mod.slug}: la imagen no tiene texto alternativo en español ({admin_url}).")
            if not mod.creator.description:
                avisos.append(
                    f"Creador {mod.creator.name}: falta la descripción en español; revisa su ficha."
                )

        if avisos:
            self.stdout.write(self.style.WARNING(f"Se encontraron {len(avisos)} aviso(s):"))
            for aviso in avisos:
                self.stdout.write(self.style.WARNING(f"  - {aviso}"))
            if options["estricto"]:
                raise CommandError("A revisión terminou con avisos.")
        else:
            self.stdout.write(self.style.SUCCESS(
                f"Sin avisos: se revisaron {articulos.count()} artículos y {mods.count()} mods publicados "
                f"(español, inglés y gallego)."
            ))

    @staticmethod
    def _comprobar_traduccion(avisos, tipo, slug, admin_url, instancia, campos):
        for codigo, etiqueta in IDIOMAS:
            sen_traducir = [campo for campo in campos if not getattr(instancia, f"{campo}_{codigo}", "").strip()]
            if sen_traducir:
                avisos.append(
                    f"{tipo.capitalize()} {slug}: faltan campos de {etiqueta} "
                    f"({', '.join(sen_traducir)}); completa la ficha: {admin_url}"
                )
