from django.contrib import admin
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render
from django.urls import path
from django.utils.html import format_html, format_html_join
from django.utils import timezone
from django.utils.translation import override
from .models import Article, ContentReport, Creator, Game, Mod, ModSuggestion
from .selectors import mods_relacionados


class PreviewAdminMixin:
    change_form_template = "admin/news/change_form_preview.html"
    preview_template = None

    def get_urls(self):
        opts = self.model._meta
        preview_url = path(
            "<path:object_id>/preview/",
            self.admin_site.admin_view(self.preview_view),
            name=f"{opts.app_label}_{opts.model_name}_preview",
        )
        return [preview_url, *super().get_urls()]

    def render_change_form(
        self, request, context, add=False, change=False, form_url="", obj=None,
    ):
        extra_context = {
            "preview_url_name": f"admin:{self.opts.app_label}_{self.opts.model_name}_preview",
            "can_preview": bool(obj and self.has_view_or_change_permission(request, obj)),
            "preview_languages": (("es", "ES"), ("en", "EN"), ("gl", "GL")),
        }
        context.update(extra_context)
        return super().render_change_form(
            request, context, add=add, change=change, form_url=form_url, obj=obj,
        )

    def preview_context(self, obj):
        raise NotImplementedError

    def preview_view(self, request, object_id):
        obj = self.get_object(request, object_id)
        if obj is None:
            raise Http404
        if not self.has_view_or_change_permission(request, obj):
            raise PermissionDenied
        language = request.GET.get("language", "es")
        allowed_languages = {code for code, _label in settings.LANGUAGES}
        if language not in allowed_languages:
            raise Http404
        with override(language):
            response = render(request, self.preview_template, self.preview_context(obj))
        response["Cache-Control"] = "private, no-store"
        return response

    @admin.display(description="Estado de traducción")
    def translation_status(self, obj):
        if obj is None:
            return "Guarda la ficha para calcular el estado de las traducciones."

        common = ("title", "category", "summary")
        if isinstance(obj, Mod):
            common += ("genre", "description", "platform")
        else:
            common += ("body", "byline")
        if obj.image:
            common += ("image_alt",)
        summaries = []
        for code, label in (("es", "ES"), ("en", "EN"), ("gl", "GL")):
            complete = sum(
                bool(getattr(obj, field if code == "es" else f"{field}_{code}", "").strip())
                for field in common
            )
            total = len(common)
            colour = "#276749" if complete == total else "#9a5b00"
            summaries.append((label, complete, total, colour))
        return format_html_join(
            " &nbsp; ",
            '<span style="color:{};font-weight:600">{} {}/{}</span>',
            summaries,
        )


@admin.register(Article)
class ArticleAdmin(PreviewAdminMixin, admin.ModelAdmin):
    preview_template = "noticias/articulo.html"
    list_display = ("title", "status", "published_at", "translation_status", "featured")
    readonly_fields = ("translation_status",)
    list_filter = ("status", "category", "featured")
    date_hierarchy = "published_at"
    search_fields = ("title", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("mods",)
    fieldsets = (
        ("Ficha compartida", {"fields": (
            "slug", "image", "image_credit_url", "read_minutes", "source",
            "status", "published_at", "featured", "position", "mods",
            "translation_status",
        )}),
        ("Español", {"fields": (
            "title", "category", "summary", "body", "byline", "image_alt",
            "image_credit",
        )}),
        ("English", {"classes": ("collapse",), "fields": (
            "title_en", "category_en", "summary_en", "body_en", "byline_en",
            "image_alt_en", "image_credit_en",
        )}),
        ("Galego", {"classes": ("collapse",), "fields": (
            "title_gl", "category_gl", "summary_gl", "body_gl", "byline_gl",
            "image_alt_gl", "image_credit_gl",
        )}),
    )

    def preview_context(self, obj):
        return {
            "seccion": "historias", "titulo": obj.display_title,
            "articulo": obj,
            "mods_relacionados": obj.mods.filter(published=True).select_related(
                "game", "creator",
            ),
            "preview_mode": True,
        }

    def save_model(self, request, obj, form, change):
        # Si se publica sin fecha, fija el momento de publicación una sola vez.
        if obj.status == Article.Status.PUBLISHED and obj.published_at is None:
            obj.published_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(Mod)
class ModAdmin(PreviewAdminMixin, admin.ModelAdmin):
    preview_template = "noticias/mod.html"
    list_display = (
        "title", "game", "creator", "published_at", "translation_status",
        "published", "featured",
    )
    readonly_fields = ("translation_status",)
    list_filter = ("published", "genre", "featured")
    date_hierarchy = "published_at"
    list_select_related = ("game", "creator")
    search_fields = ("title", "game__title")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        ("Ficha compartida", {"fields": (
            "slug", "game", "creator", "image", "image_credit_url", "source",
            "source_extra", "published_at", "published", "featured", "position",
            "translation_status",
        )}),
        ("Español", {"fields": (
            "title", "category", "genre", "summary", "description", "version",
            "platform", "source_extra_label", "instructions", "installation_note",
            "image_alt", "image_credit",
        )}),
        ("English", {"classes": ("collapse",), "fields": (
            "title_en", "category_en", "genre_en", "summary_en", "description_en",
            "version_en", "platform_en", "source_extra_label_en", "instructions_en",
            "installation_note_en", "image_alt_en", "image_credit_en",
        )}),
        ("Galego", {"classes": ("collapse",), "fields": (
            "title_gl", "category_gl", "genre_gl", "summary_gl", "description_gl",
            "version_gl", "platform_gl", "source_extra_label_gl", "instructions_gl",
            "installation_note_gl", "image_alt_gl", "image_credit_gl",
        )}),
    )

    def preview_context(self, obj):
        return {
            "seccion": "mods", "titulo": obj.display_title,
            "mod": obj,
            "mods_relacionados": mods_relacionados(obj),
            "preview_mode": True,
        }


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Español", {"fields": ("title",)}),
        ("English", {"classes": ("collapse",), "fields": ("title_en",)}),
        ("Galego", {"classes": ("collapse",), "fields": ("title_gl",)}),
    )


@admin.register(Creator)
class CreatorAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Ficha compartida", {"fields": ("website", "initials", "color")}),
        ("Español", {"fields": ("name", "description")}),
        ("English", {"classes": ("collapse",), "fields": ("name_en", "description_en")}),
        ("Galego", {"classes": ("collapse",), "fields": ("name_gl", "description_gl")}),
    )


@admin.register(ModSuggestion)
class ModSuggestionAdmin(admin.ModelAdmin):
    list_display = ("title", "game", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "game", "reason", "contact_email")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"


@admin.register(ContentReport)
class ContentReportAdmin(admin.ModelAdmin):
    list_display = ("content_link", "category", "status", "created_at")
    list_filter = ("status", "category", "created_at")
    search_fields = ("content_title", "content_slug", "details", "contact_email")
    date_hierarchy = "created_at"
    readonly_fields = (
        "content_link", "content_type", "content_title", "content_slug",
        "details", "contact_email", "created_at",
    )
    fields = (
        "status", "category", "content_link", "content_type", "content_title",
        "content_slug", "details", "contact_email", "created_at",
    )

    @admin.display(description="Ficha", ordering="content_title")
    def content_link(self, obj):
        return format_html('<a href="{}">{}</a>', obj.content_path, obj.content_title)

    def has_add_permission(self, request):
        return False


admin.site.site_header = "Redacción de ModNoticias"
admin.site.site_title = "ModNoticias"
