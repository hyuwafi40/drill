from django import forms
from core.models.maindata import MataPelajaran


class MapelForm(forms.ModelForm):
    class Meta:
        model = MataPelajaran
        fields = ["kode", "nama"]
