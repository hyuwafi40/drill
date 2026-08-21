from django.db import models
from solo.models import SingletonModel


class BaseConfig(SingletonModel):
    nama_developer = models.CharField(max_length=100, default="")
    instagram_developer = models.URLField(max_length=200, blank=True, null=True)
    youtube_developer = models.URLField(max_length=200, blank=True, null=True)
    nama_aplikasi = models.CharField(max_length=100, default="SmartSchool")
    deskripsi_aplikasi = models.TextField(blank=True, null=True)
    versi_aplikasi = models.CharField(max_length=20, default="1.0.0")

    def __str__(self):
        return self.nama_aplikasi

    class Meta:
        verbose_name = "Konfigurasi Aplikasi"
        verbose_name_plural = "Konfigurasi Aplikasi"
