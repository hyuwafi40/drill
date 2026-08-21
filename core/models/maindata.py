from django.db import models
from core.utilities.constants import SEMESTER_CHOICES


class TahunAjaran(models.Model):
    tahun_mulai = models.CharField(max_length=4)
    tahun_selesai = models.CharField(max_length=4)
    semester = models.CharField(max_length=6, choices=SEMESTER_CHOICES)
    is_active = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Tahun Ajaran"
        verbose_name_plural = "Tahun Ajaran"

    def __str__(self):
        return f"{self.tahun_mulai}/{self.tahun_selesai} - {self.semester}"

    def save(self, *args, **kwargs):
        if self.is_active:
            TahunAjaran.objects.exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


class MataPelajaran(models.Model):
    kode = models.CharField(max_length=20, unique=True)
    nama = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Mata Pelajaran"
        verbose_name_plural = "Mata Pelajaran"

    def __str__(self):
        return f"{self.kode} - {self.nama}"
