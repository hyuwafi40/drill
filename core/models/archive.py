from django.db import models


class Archive(models.Model):
    tahun_ajaran = models.CharField(max_length=9)
    semester = models.CharField(max_length=6)
    mainkelas = models.CharField(max_length=10)
    subkelas = models.CharField(max_length=10)
    nisn = models.CharField(max_length=20)
    nama_lengkap = models.CharField(max_length=200)
    gender = models.CharField(max_length=1)
    p1 = models.PositiveIntegerField(default=0)
    p1_deskripsi = models.CharField(max_length=200, blank=True)
    p2 = models.PositiveIntegerField(default=0)
    p2_deskripsi = models.CharField(max_length=200, blank=True)
    p3 = models.PositiveIntegerField(default=0)
    p3_deskripsi = models.CharField(max_length=200, blank=True)
    p4 = models.PositiveIntegerField(default=0)
    p4_deskripsi = models.CharField(max_length=200, blank=True)
    p5 = models.PositiveIntegerField(default=0)
    p5_deskripsi = models.CharField(max_length=200, blank=True)
    k1 = models.PositiveIntegerField(default=0)
    k1_deskripsi = models.CharField(max_length=200, blank=True)
    k2 = models.PositiveIntegerField(default=0)
    k2_deskripsi = models.CharField(max_length=200, blank=True)
    k3 = models.PositiveIntegerField(default=0)
    k3_deskripsi = models.CharField(max_length=200, blank=True)
    midtest = models.PositiveIntegerField(default=0)
    finaltest = models.PositiveIntegerField(default=0)
    rata_pengetahuan = models.PositiveIntegerField(default=0)
    rata_keterampilan = models.PositiveIntegerField(default=0)
    nilai_raport = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Arsip Penilaian"
        verbose_name_plural = "Arsip Penilaian"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Arsip {self.nisn} - {self.tahun_ajaran}"
