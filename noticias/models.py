from django.conf import settings
from django.db import models
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import get_language, gettext_lazy as _
from urllib.parse import urlparse


class ContenidoConImagen(models.Model):
    """Campos compartidos por artículos y mods, sin crear otra tabla."""
    image = models.CharField("Imagen: ruta estática o URL", max_length=1000, blank=True)
    image_alt = models.CharField("Texto alternativo", max_length=300, blank=True)
    image_credit = models.CharField("Crédito", max_length=200, blank=True)
    image_alt_en = models.CharField("Texto alternativo (inglés)", max_length=300, blank=True)
    image_credit_en = models.CharField("Crédito de la imagen (inglés)", max_length=200, blank=True)
    image_alt_gl = models.CharField("Texto alternativo (gallego)", max_length=300, blank=True)
    image_credit_gl = models.CharField("Crédito de la imagen (gallego)", max_length=200, blank=True)
    image_credit_url = models.URLField("Fuente de la imagen", max_length=1000, blank=True)

    class Meta:
        abstract = True

    @property
    def url_imagen(self):
        if not self.image:
            return ""
        return self.image if self.image.startswith(("https://", "http://")) else static(self.image)

    @property
    def display_image_alt(self):
        return self.translated("image_alt")

    @property
    def display_image_credit(self):
        return self.translated("image_credit")

    def translated(self, field):
        """Usa la traducción pedida y recurre al español si falta ese campo."""
        language = get_language()
        suffix = "gl" if language.startswith("gl") else "en" if language.startswith("en") else None
        translation = getattr(self, f"{field}_{suffix}", "") if suffix else ""
        return translation or getattr(self, field)


class Game(models.Model):
    title = models.CharField("Videojuego", max_length=250, unique=True)
    title_en = models.CharField("Videojuego (inglés)", max_length=250, blank=True)
    title_gl = models.CharField("Videojuego (gallego)", max_length=250, blank=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "videojuego"
        verbose_name_plural = "videojuegos"

    def __str__(self):
        return self.title

    @property
    def display_title(self):
        language = get_language()
        suffix = "gl" if language.startswith("gl") else "en" if language.startswith("en") else None
        return (getattr(self, f"title_{suffix}", "") if suffix else "") or self.title


class Creator(models.Model):
    name = models.CharField("Nombre", max_length=200, unique=True)
    name_en = models.CharField("Nombre en inglés", max_length=200, blank=True)
    name_gl = models.CharField("Nome en gallego", max_length=200, blank=True)
    description = models.TextField("Presentación", blank=True)
    description_en = models.TextField("Presentación (inglés)", blank=True)
    description_gl = models.TextField("Presentación (gallego)", blank=True)
    website = models.URLField("Web", max_length=1000, blank=True)
    initials = models.CharField("Siglas", max_length=10, blank=True)
    color = models.CharField("Color de tarjeta", max_length=20, choices=[
        ("creator-lucia", "Rosa"), ("creator-marcos", "Azul"), ("creator-nora", "Amarillo"),
    ], default="creator-lucia")

    class Meta:
        ordering = ["name"]
        verbose_name = "creador"
        verbose_name_plural = "creadores"

    def __str__(self):
        return self.name

    @property
    def display_name(self):
        language = get_language()
        suffix = "gl" if language.startswith("gl") else "en" if language.startswith("en") else None
        return (getattr(self, f"name_{suffix}", "") if suffix else "") or self.name

    @property
    def display_description(self):
        language = get_language()
        suffix = "gl" if language.startswith("gl") else "en" if language.startswith("en") else None
        return (getattr(self, f"description_{suffix}", "") if suffix else "") or self.description

    @property
    def featured_image_mod(self):
        """First associated mod with artwork, using prefetched mods when available."""
        return next((mod for mod in self.mods.all() if mod.image), None)


class Mod(ContenidoConImagen):
    """Ficha pública de un mod, enlazada a su videojuego y equipo creador."""
    slug = models.SlugField("Identificador para la URL", unique=True)
    title = models.CharField("Título", max_length=250)
    title_en = models.CharField("Título (inglés)", max_length=250, blank=True)
    title_gl = models.CharField("Título (gallego)", max_length=250, blank=True)
    game = models.ForeignKey(Game, verbose_name="Videojuego", on_delete=models.PROTECT, related_name="mods")
    creator = models.ForeignKey(Creator, verbose_name="Creador", on_delete=models.PROTECT, related_name="mods")
    category = models.CharField("Tipo", max_length=100)
    category_en = models.CharField("Tipo (inglés)", max_length=100, blank=True)
    category_gl = models.CharField("Tipo (gallego)", max_length=100, blank=True)
    genre = models.CharField("Género", max_length=50, db_index=True)
    genre_en = models.CharField("Género (inglés)", max_length=50, blank=True)
    genre_gl = models.CharField("Género (gallego)", max_length=50, blank=True)
    summary = models.TextField("Resumen")
    summary_en = models.TextField("Resumen (inglés)", blank=True)
    summary_gl = models.TextField("Resumo (gallego)", blank=True)
    description = models.TextField("Descripción")
    description_en = models.TextField("Descripción (inglés)", blank=True)
    description_gl = models.TextField("Descrición (gallego)", blank=True)
    version = models.CharField("Versión", max_length=150, blank=True)
    version_en = models.CharField("Versión (inglés)", max_length=150, blank=True)
    version_gl = models.CharField("Versión (gallego)", max_length=150, blank=True)
    platform = models.CharField("Plataforma", max_length=150)
    platform_en = models.CharField("Plataforma (inglés)", max_length=150, blank=True)
    platform_gl = models.CharField("Plataforma (gallego)", max_length=150, blank=True)
    source = models.URLField("Fuente original", max_length=1000)
    source_extra = models.URLField("Enlace adicional", max_length=1000, blank=True)
    source_extra_label = models.CharField(
        "Texto del enlace adicional", max_length=150, blank=True,
    )
    source_extra_label_en = models.CharField(
        "Texto del enlace adicional (inglés)", max_length=150, blank=True,
    )
    source_extra_label_gl = models.CharField(
        "Texto del enlace adicional (gallego)", max_length=150, blank=True,
    )
    instructions = models.TextField("Instalación: un paso por línea", blank=True)
    instructions_en = models.TextField("Instalación en inglés", blank=True)
    instructions_gl = models.TextField("Instalación en gallego", blank=True)
    installation_note = models.TextField("Nota de instalación", blank=True)
    installation_note_en = models.TextField(
        "Nota de instalación (inglés)", blank=True,
    )
    installation_note_gl = models.TextField(
        "Nota de instalación (gallego)", blank=True,
    )
    published = models.BooleanField("Visible", default=True, db_index=True)
    published_at = models.DateTimeField(
        "Fecha de publicación", default=timezone.now, db_index=True,
    )
    featured = models.BooleanField("Destacado en portada", default=False)
    position = models.PositiveIntegerField("Orden", default=0)

    class Meta:
        ordering = ["position", "title"]
        verbose_name = "mod"
        verbose_name_plural = "mods"

    def __str__(self):
        return self.title

    @property
    def display_title(self):
        return self.translated("title")

    @property
    def display_category(self):
        return self.translated("category")

    @property
    def display_genre(self):
        return self.translated("genre")

    @property
    def display_summary(self):
        return self.translated("summary")

    @property
    def display_description(self):
        return self.translated("description")

    @property
    def display_version(self):
        return self.translated("version")

    @property
    def display_platform(self):
        return self.translated("platform")

    @property
    def display_source_extra_label(self):
        return self.translated("source_extra_label")

    @property
    def display_game(self):
        return self.game.display_title

    @property
    def display_creator(self):
        return self.creator.display_name

    def get_absolute_url(self):
        return reverse("noticias:mod", args=[self.slug])

    @property
    def dominio_fuente(self):
        return urlparse(self.source).netloc.removeprefix("www.")

    @property
    def pasos_instalacion(self):
        return [
            line.strip()
            for line in self.translated("instructions").splitlines()
            if line.strip()
        ]

    @property
    def display_installation_note(self):
        return self.translated("installation_note")


class ModSuggestion(models.Model):
    """Propuesta privada que un editor revisa antes de publicar."""
    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        REVIEWED = "reviewed", "Revisada"
        REJECTED = "rejected", "Descartada"

    title = models.CharField("Nombre del mod", max_length=200)
    game = models.CharField("Videojuego", max_length=160)
    source_url = models.URLField("Enlace del mod", max_length=1000)
    reason = models.TextField("Motivo", blank=True, max_length=1200)
    contact_email = models.EmailField("Correo de contacto", blank=True)
    status = models.CharField(
        "Estado", max_length=12, choices=Status.choices,
        default=Status.PENDING, db_index=True,
    )
    created_at = models.DateTimeField("Fecha de envío", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "propuesta de mod"
        verbose_name_plural = "propuestas de mods"

    def __str__(self):
        return f"{self.title} ({self.game})"


class Article(ContenidoConImagen):
    """Artículo editorial con estado, fecha de publicación y traducciones."""
    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        PUBLISHED = "published", "Publicado"
        ARCHIVED = "archived", "Archivado"

    slug = models.SlugField("Identificador para la URL", unique=True)
    title = models.CharField("Título", max_length=250)
    title_en = models.CharField("Título (inglés)", max_length=250, blank=True)
    title_gl = models.CharField("Título (gallego)", max_length=250, blank=True)
    category = models.CharField("Categoría", max_length=100)
    category_en = models.CharField("Categoría (inglés)", max_length=100, blank=True)
    category_gl = models.CharField("Categoría (gallego)", max_length=100, blank=True)
    summary = models.TextField("Entradilla")
    summary_en = models.TextField("Entradilla (inglés)", blank=True)
    summary_gl = models.TextField("Entradilla (gallego)", blank=True)
    body = models.TextField("Texto: separa los párrafos con una línea vacía")
    body_en = models.TextField("Texto en inglés", blank=True)
    body_gl = models.TextField("Texto en gallego", blank=True)
    byline = models.CharField(
        "Firma", max_length=250, default="Redacción ModNoticias",
    )
    byline_en = models.CharField("Firma (inglés)", max_length=250, blank=True)
    byline_gl = models.CharField("Firma (gallego)", max_length=250, blank=True)
    read_minutes = models.PositiveSmallIntegerField(
        "Minutos de lectura", default=3,
    )
    source = models.URLField("Fuente principal", max_length=1000, blank=True)
    status = models.CharField(
        "Estado", max_length=12, choices=Status.choices,
        default=Status.DRAFT, db_index=True,
    )
    published_at = models.DateTimeField("Fecha de publicación", null=True, blank=True)
    featured = models.BooleanField("Primera plana", default=False)
    position = models.PositiveIntegerField("Orden", default=0)
    mods = models.ManyToManyField(
        Mod, verbose_name="Mods relacionados", blank=True, related_name="articles",
    )

    class Meta:
        ordering = ["position", "-published_at", "title"]
        verbose_name = "artículo"
        verbose_name_plural = "artículos"

    def __str__(self):
        return self.title

    @property
    def display_title(self):
        return self.translated("title")

    @property
    def display_category(self):
        return self.translated("category")

    @property
    def display_summary(self):
        return self.translated("summary")

    @property
    def display_body(self):
        return self.translated("body")

    @property
    def display_byline(self):
        return self.translated("byline")

    def get_absolute_url(self):
        return reverse("noticias:articulo", args=[self.slug])


class ContentReport(models.Model):
    """Aviso de un lector sobre una ficha pública."""

    class ContentType(models.TextChoices):
        MOD = "mod", _("Mod")
        ARTICLE = "article", _("Article")

    class Category(models.TextChoices):
        BROKEN_LINK = "broken_link", _("Broken link")
        OUTDATED_INFO = "outdated_info", _("Outdated information")
        IMAGE_ISSUE = "image_issue", _("Image or credit issue")
        CORRECTION = "correction", _("Correction or missing information")
        OTHER = "other", _("Other")

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        REVIEWED = "reviewed", "Revisado"
        RESOLVED = "resolved", "Resuelto"

    content_type = models.CharField(
        "Tipo de ficha", max_length=12, choices=ContentType.choices,
    )
    content_title = models.CharField("Título de la ficha", max_length=250)
    content_slug = models.SlugField("Identificador de la ficha", max_length=250)
    content_path = models.CharField("Ruta de la ficha", max_length=300)
    category = models.CharField(
        "Tipo de aviso", max_length=24, choices=Category.choices,
    )
    details = models.TextField("Detalles", max_length=1200)
    contact_email = models.EmailField("Correo de contacto", blank=True)
    status = models.CharField(
        "Estado", max_length=12, choices=Status.choices,
        default=Status.PENDING, db_index=True,
    )
    created_at = models.DateTimeField("Fecha de envío", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "aviso de ficha"
        verbose_name_plural = "avisos de fichas"

    def __str__(self):
        return f"{self.content_title} ({self.get_category_display()})"


def biblioteca_vacia():
    return {"collections": [], "favorites": [], "stories": []}


class UserLibrary(models.Model):
    """Biblioteca personal sincronizada de una cuenta registrada."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="modnoticias_library",
        verbose_name="usuario",
    )
    data = models.JSONField("Biblioteca", default=biblioteca_vacia)
    updated_at = models.DateTimeField("Última sincronización", auto_now=True)

    class Meta:
        verbose_name = "biblioteca de usuario"
        verbose_name_plural = "bibliotecas de usuarios"

    def __str__(self):
        return f"Biblioteca de {self.user}"
