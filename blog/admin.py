from django.contrib import admin
from blog.models import Hero


@admin.register(Hero)
class HeroAdmin(admin.ModelAdmin):
    list_display = ("nama", "urutan")
    ordering = ("urutan",)
