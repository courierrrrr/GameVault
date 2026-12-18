from django.contrib import admin
from django.utils.html import format_html

from .models import Categories, Game, Platform, Studio


@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    list_display = ("name", "game_count")
    search_fields = ("name",)

    @admin.display(description="Games")
    def game_count(self, obj):
        return obj.game_set.count()


@admin.register(Studio)
class StudioAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "founded")
    list_filter = ("country",)
    search_fields = ("name", "country")


@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ("name", "manufacturer", "release_date")
    list_filter = ("manufacturer",)
    search_fields = ("name", "manufacturer")


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("title", "studio", "release_date", "metacritic_score", "user_rating", "cover")
    list_filter = ("categories", "platform", "studio", "user_rating")
    search_fields = ("title", "description", "studio__name")
    filter_horizontal = ("categories", "platform")
    date_hierarchy = "release_date"
    list_select_related = ("studio",)

    @admin.display(description="Cover")
    def cover(self, obj):
        if not obj.cover_image:
            return "-"
        return format_html('<img src="{}" style="height:48px;border-radius:4px">', obj.cover_image.url)
