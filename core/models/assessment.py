from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from core.models.student import Student
from core.models.maindata import MataPelajaran, TahunAjaran
from core.utilities.constants import PENGETAHUAN_TYPE_CHOICES, KETERAMPILAN_TYPE_CHOICES


class BaseScore(models.Model):
    score = models.PositiveIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    mapel = models.ForeignKey(MataPelajaran, on_delete=models.CASCADE)
    tahun_ajaran = models.ForeignKey(TahunAjaran, on_delete=models.CASCADE)

    class Meta:
        abstract = True


class Pengetahuan(BaseScore):
    type = models.CharField(max_length=2, choices=PENGETAHUAN_TYPE_CHOICES)
    deskripsi = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Pengetahuan"
        verbose_name_plural = "Pengetahuan"

    def __str__(self):
        return f"{self.student} | {self.mapel} | {self.type}: {self.score}"


class Keterampilan(BaseScore):
    type = models.CharField(max_length=2, choices=KETERAMPILAN_TYPE_CHOICES)
    deskripsi = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Keterampilan"
        verbose_name_plural = "Keterampilan"

    def __str__(self):
        return f"{self.student} | {self.mapel} | {self.type}: {self.score}"


class Midtest(BaseScore):
    class Meta:
        verbose_name = "Midtest"
        verbose_name_plural = "Midtest"
        unique_together = ("student", "mapel", "tahun_ajaran")

    def __str__(self):
        return f"{self.student} | {self.mapel} | Midtest: {self.score}"


class Finaltest(BaseScore):
    class Meta:
        verbose_name = "Finaltest"
        verbose_name_plural = "Finaltest"
        unique_together = ("student", "mapel", "tahun_ajaran")

    def __str__(self):
        return f"{self.student} | {self.mapel} | Finaltest: {self.score}"


class Raport(models.Model):
    pengetahuan_score = models.PositiveIntegerField(default=0)
    keterampilan_score = models.PositiveIntegerField(default=0)
    midtest_score = models.PositiveIntegerField(default=0)
    finaltest_score = models.PositiveIntegerField(default=0)
    score = models.PositiveIntegerField(default=0)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    mapel = models.ForeignKey(MataPelajaran, on_delete=models.CASCADE)
    tahun_ajaran = models.ForeignKey(TahunAjaran, on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Raport"
        verbose_name_plural = "Raport"
        unique_together = ("student", "mapel", "tahun_ajaran")

    def __str__(self):
        return f"Raport {self.student} | {self.mapel} | {self.tahun_ajaran}"
