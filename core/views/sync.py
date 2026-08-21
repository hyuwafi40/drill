from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views import View
from core.models.maindata import TahunAjaran
from core.utilities.sync import bulk_create_assessments


class SyncView(LoginRequiredMixin, View):
    template_name = "core/set.html"

    def get(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        context = {
            "tahun_aktif": tahun_aktif,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        if not tahun_aktif:
            messages.error(
                request,
                "Tidak ada tahun ajaran aktif. Silakan aktifkan satu terlebih dahulu.",
            )
            return redirect("core:set")

        try:
            created = bulk_create_assessments(tahun_aktif)
            if created > 0:
                messages.success(
                    request,
                    f"Berhasil membuat {created} data penilaian baru untuk tahun {tahun_aktif}.",
                )
            else:
                messages.info(
                    request,
                    f"Semua data penilaian untuk tahun {tahun_aktif} sudah lengkap, tidak ada yang baru.",
                )
        except Exception as e:
            messages.error(request, f"Terjadi kesalahan saat sinkronisasi: {str(e)}")

        return redirect("core:set")
