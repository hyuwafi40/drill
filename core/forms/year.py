from django import forms
from core.models.maindata import TahunAjaran
from core.utilities.constants import SEMESTER_CHOICES


class TahunAjaranForm(forms.ModelForm):
    class Meta:
        model = TahunAjaran
        fields = ["tahun_mulai", "tahun_selesai", "semester", "is_active"]
        widgets = {
            "tahun_mulai": forms.TextInput(attrs={"maxlength": 4}),
            "tahun_selesai": forms.TextInput(attrs={"maxlength": 4}),
            "semester": forms.Select(choices=SEMESTER_CHOICES),
            "is_active": forms.CheckboxInput(),
        }

    def clean_tahun_mulai(self):
        data = self.cleaned_data["tahun_mulai"]
        if not data.isdigit() or len(data) != 4:
            raise forms.ValidationError("Harus 4 digit angka.")
        return data

    def clean_tahun_selesai(self):
        data = self.cleaned_data["tahun_selesai"]
        if not data.isdigit() or len(data) != 4:
            raise forms.ValidationError("Harus 4 digit angka.")
        return data

    def clean(self):
        cleaned = super().clean()
        mulai = cleaned.get("tahun_mulai")
        selesai = cleaned.get("tahun_selesai")
        if mulai and selesai and int(mulai) > int(selesai):
            raise forms.ValidationError(
                "Tahun mulai tidak boleh lebih besar dari tahun selesai."
            )
        return cleaned
