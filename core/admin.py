from django.contrib import admin
from django.utils.html import format_html
from solo.admin import SingletonModelAdmin
from core.models import (
    BaseConfig,
    TahunAjaran,
    MataPelajaran,
    Student,
    Pengetahuan,
    Keterampilan,
    Midtest,
    Finaltest,
    Raport,
    Archive,
)


@admin.register(BaseConfig)
class BaseConfigAdmin(SingletonModelAdmin):
    pass


@admin.register(TahunAjaran)
class TahunAjaranAdmin(admin.ModelAdmin):
    list_display = ("tahun_mulai", "tahun_selesai", "semester", "is_active")
    list_filter = ("is_active", "semester")
    search_fields = ("tahun_mulai", "tahun_selesai")
    ordering = ("-tahun_mulai",)


@admin.register(MataPelajaran)
class MataPelajaranAdmin(admin.ModelAdmin):
    list_display = ("kode", "nama")
    search_fields = ("kode", "nama")
    ordering = ("kode",)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "nisn",
        "nama_lengkap",
        "mainkelas",
        "subkelas",
        "gender",
        "foto_thumbnail",
    )
    list_filter = ("gender", "mainkelas", "subkelas")
    search_fields = ("nisn", "nama_lengkap")
    ordering = ("mainkelas", "subkelas", "nama_lengkap")
    readonly_fields = ("foto_thumbnail",)

    def foto_thumbnail(self, obj):
        """Display small preview of student photo."""
        if obj.foto:
            return format_html(
                '<img src="{}" height="50" />',
                obj.foto.url,
            )
        return "-"

    foto_thumbnail.short_description = "Foto"


class BaseScoreAdmin(admin.ModelAdmin):
    list_display = ("student", "mapel", "tahun_ajaran", "score")
    list_filter = ("tahun_ajaran", "mapel")
    search_fields = (
        "student__nisn",
        "student__nama_lengkap",
        "mapel__nama",
    )
    ordering = ("student", "mapel")
    autocomplete_fields = ("student", "mapel", "tahun_ajaran")


@admin.register(Pengetahuan)
class PengetahuanAdmin(BaseScoreAdmin):
    list_display = BaseScoreAdmin.list_display + ("type",)
    list_filter = BaseScoreAdmin.list_filter + ("type",)


@admin.register(Keterampilan)
class KeterampilanAdmin(BaseScoreAdmin):
    list_display = BaseScoreAdmin.list_display + ("type",)
    list_filter = BaseScoreAdmin.list_filter + ("type",)


@admin.register(Midtest)
class MidtestAdmin(BaseScoreAdmin):
    pass


@admin.register(Finaltest)
class FinaltestAdmin(BaseScoreAdmin):
    pass


@admin.register(Raport)
class RaportAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "mapel",
        "tahun_ajaran",
        "pengetahuan_score",
        "keterampilan_score",
        "midtest_score",
        "finaltest_score",
        "score",
    )
    list_filter = ("tahun_ajaran", "mapel")
    search_fields = (
        "student__nisn",
        "student__nama_lengkap",
        "mapel__nama",
    )
    ordering = ("student", "mapel")
    autocomplete_fields = ("student", "mapel", "tahun_ajaran")
    readonly_fields = (
        "student",
        "mapel",
        "tahun_ajaran",
        "pengetahuan_score",
        "keterampilan_score",
        "midtest_score",
        "finaltest_score",
        "score",
    )


@admin.register(Archive)
class ArchiveAdmin(admin.ModelAdmin):
    list_display = (
        "nisn",
        "nama_lengkap",
        "tahun_ajaran",
        "semester",
        "nilai_raport",
        "created_at",
    )
    list_filter = ("tahun_ajaran", "semester", "mainkelas", "subkelas")
    search_fields = ("nisn", "nama_lengkap")
    ordering = ("-created_at", "tahun_ajaran", "mainkelas", "subkelas")
    readonly_fields = [
        field.name for field in Archive._meta.get_fields() if not field.auto_created
    ]
