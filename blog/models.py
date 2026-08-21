from django.db import models


class Hero(models.Model):
    nama = models.CharField(max_length=100)
    url_gambar = models.URLField()
    urutan = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Hero Slider"
        verbose_name_plural = "Hero Slider"
        ordering = ["urutan"]

    def __str__(self):
        return self.nama
