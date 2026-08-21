from django.db import models
from core.utilities.constants import GENDER_CHOICES


def student_photo_upload(instance, filename):
    return f"student_photos/{instance.nisn}/{filename}"


class Student(models.Model):
    nisn = models.CharField(max_length=20, unique=True)
    mainkelas = models.CharField(max_length=10)
    subkelas = models.CharField(max_length=10)
    nama_lengkap = models.CharField(max_length=200)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    foto = models.ImageField(upload_to=student_photo_upload, blank=True, null=True)

    class Meta:
        verbose_name = "Siswa"
        verbose_name_plural = "Siswa"

    def __str__(self):
        return f"{self.nisn} - {self.nama_lengkap}"
