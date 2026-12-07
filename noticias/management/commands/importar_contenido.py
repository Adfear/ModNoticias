"""Importa una sola vez el contenido de la web anterior sin sobrescribir ediciones."""
import json
import re
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from noticias.models import Article, Creator, Game, Mod
from noticias.translations import (
    ARTICLES as ARTICLES_EN,
    CREATORS as CREATORS_EN,
    CREATOR_NAMES as CREATOR_NAMES_EN,
    MODS as MODS_EN,
)
from noticias.translations_gl import (
    ARTICLES as ARTICLES_GL,
    CREATORS as CREATORS_GL,
    CREATOR_NAMES as CREATOR_NAMES_GL,
    MODS as MODS_GL,
)


class Command(BaseCommand):
    help = "Importa el contenido editorial inicial. Conserva las ediciones existentes."

    def add_arguments(self, parser):
        parser.add_argument(
            "--archivo",
            type=Path,
            default=settings.BASE_DIR / "datos/contenido_inicial.json",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            contenido = json.loads(options["archivo"].read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise CommandError(f"No se pudo leer el archivo de contenido: {error}") from error

        for clave in ("mods", "articles"):
            if not isinstance(contenido.get(clave), dict):
                raise CommandError(f"El archivo debe incluir un objeto '{clave}'.")

        for posicion, (slug, datos) in enumerate(contenido["mods"].items()):
            game, _ = Game.objects.get_or_create(title=datos["game"])
            creator, _ = Creator.objects.get_or_create(name=datos["author"])
            instrucciones = contenido.get("instructions", {}).get(slug, {})
            # get_or_create importa lo que falta sin reemplazar ediciones del admin.
            mod, _ = Mod.objects.get_or_create(slug=slug, defaults={
                "title": datos["title"], "game": game, "creator": creator,
                "category": datos["category"], "genre": datos["filterCategory"],
                "summary": datos["summary"], "description": datos["description"],
                "version": datos["version"], "platform": datos["platform"],
                "source": datos["source"], "source_extra": datos.get("sourceExtra", ""),
                "source_extra_label": datos.get("sourceExtraLabel", ""),
                "instructions": "\n".join(instrucciones.get("steps", [])),
                "installation_note": instrucciones.get("note", ""),
                "featured": True, "position": posicion,
                **self.campos_imagen(datos),
                **self.campos_traduccion(MODS_EN.get(slug, {}), "en"),
                **self.campos_traduccion(MODS_GL.get(slug, {}), "gl"),
            })
            self.completar_traduccion(mod, MODS_EN.get(slug, {}), "en")
            self.completar_traduccion(mod, MODS_GL.get(slug, {}), "gl")
        for posicion, (slug, datos) in enumerate(contenido["articles"].items()):
            minutos = re.search(r"(\d+) min", datos["byline"])
            article, creado = Article.objects.get_or_create(slug=slug, defaults={
                "title": datos["title"], "category": datos["category"],
                "summary": datos["deck"], "body": "\n\n".join(datos["paragraphs"]),
                "byline": datos["byline"], "source": datos.get("source", ""),
                "read_minutes": int(minutos[1]) if minutos else 3,
                "status": Article.Status.PUBLISHED, "featured": slug == "genesis",
                "published_at": datetime.fromisoformat("2026-11-15T00:00:00+01:00") if slug == "genesis" else None,
                "position": posicion, **self.campos_imagen(datos),
                **self.campos_traduccion(ARTICLES_EN.get(slug, {}), "en"),
                **self.campos_traduccion(ARTICLES_GL.get(slug, {}), "gl"),
            })
            # Los registros publicados antiguos podían no tener fecha; completa solo ese dato.
            if article.status == Article.Status.PUBLISHED and article.published_at is None:
                article.published_at = timezone.now()
                article.save(update_fields=["published_at"])

            self.completar_traduccion(article, ARTICLES_EN.get(slug, {}), "en")
            self.completar_traduccion(article, ARTICLES_GL.get(slug, {}), "gl")
            if creado:
                article.mods.set(Mod.objects.filter(slug=slug))
        perfiles = {
            "Age of the Ring Team": ("AOTR", "creator-lucia", "https://ageofthering.net/", "Equipo detrás de Age of the Ring, con nuevas facciones, mapas y campañas."),
            "DeityVengy y colaboradores": ("SWG", "creator-marcos", "https://genesismodlist.com/", "Creadores de Star Wars Genesis, una modlist que transforma Starfield."),
            "th0mk y colaboradores": ("NFS", "creator-nora", "https://github.com/th0mk/nfsu2-web", "Desarrolladores de la recompilación de Need for Speed: Underground 2 para navegador."),
            "whompay y colaboradores": ("GFR", "creator-marcos", "https://github.com/whompay/GodfatherReborn", "Equipo que desarrolla una adaptación para Windows de The Godfather: The Don's Edition."),
        }
        for name, (initials, color, website, description) in perfiles.items():
            Creator.objects.filter(name=name, description="").update(initials=initials, color=color, website=website, description=description)
            creator = Creator.objects.filter(name=name).first()
            if creator:
                fields = []
                if not creator.description_en and name in CREATORS_EN:
                    creator.description_en = CREATORS_EN[name]
                    fields.append("description_en")
                if not creator.name_en and name in CREATOR_NAMES_EN:
                    creator.name_en = CREATOR_NAMES_EN[name]
                    fields.append("name_en")
                if not creator.description_gl and name in CREATORS_GL:
                    creator.description_gl = CREATORS_GL[name]
                    fields.append("description_gl")
                if not creator.name_gl and name in CREATOR_NAMES_GL:
                    creator.name_gl = CREATOR_NAMES_GL[name]
                    fields.append("name_gl")
                if fields:
                    creator.save(update_fields=fields)
        self.stdout.write(self.style.SUCCESS(f"Contenido disponible: {Article.objects.count()} historias y {Mod.objects.count()} mods."))

    @staticmethod
    def campos_imagen(datos):
        return {
            "image": datos.get("image", ""),
            "image_alt": datos.get("imageAlt", ""),
            "image_credit": datos.get("imageCredit", ""),
            "image_credit_url": datos.get("imageCreditUrl", ""),
        }

    @staticmethod
    def campos_traduccion(datos, idioma):
        return {f"{campo}_{idioma}": valor for campo, valor in datos.items()}

    @staticmethod
    def completar_traduccion(instancia, datos, idioma):
        """Rellena solo campos de traducción vacíos; no pisa cambios editoriales."""
        campos = []
        for campo, valor in datos.items():
            nombre = f"{campo}_{idioma}"
            if hasattr(instancia, nombre) and not getattr(instancia, nombre):
                setattr(instancia, nombre, valor)
                campos.append(nombre)
        if campos:
            instancia.save(update_fields=campos)
