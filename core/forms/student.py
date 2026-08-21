from django import forms
from core.models.student import Student
from core.utilities.constants import GENDER_CHOICES


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["nisn", "mainkelas", "subkelas", "nama_lengkap", "gender", "foto"]
        widgets = {
            "gender": forms.Select(choices=GENDER_CHOICES),
        }
