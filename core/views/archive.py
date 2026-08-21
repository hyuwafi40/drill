import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Max
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views import View
from core.models.archive import Archive
from core.models.maindata import TahunAjaran
from core.utilities.archive import bulk_create_archive, export_archives_to_excel


class ArchiveView(LoginRequiredMixin, View):
    template_name = "core/set.html"

    def get(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        batches = (
            Archive.objects.values("tahun_ajaran", "semester")
            .annotate(
                total_siswa=Count("id"),
                mainkelas_count=Count("mainkelas", distinct=True),
                subkelas_count=Count("subkelas", distinct=True),
                last_created=Max("created_at"),
            )
            .order_by("-tahun_ajaran", "-semester")
        )
        context = {
            "tahun_aktif": tahun_aktif,
            "archive_json": json.dumps(
                [
                    {
                        "tahun_ajaran": b["tahun_ajaran"],
                        "semester": b["semester"],
                        "total_siswa": b["total_siswa"],
                        "total_mainkelas": b["mainkelas_count"],
                        "total_subkelas": b["subkelas_count"],
                        "last_created": b["last_created"].strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    for b in batches
                ]
            ),
        }
        return render(request, self.template_name, context)

    def post(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        if not tahun_aktif:
            messages.error(request, "Tidak ada tahun ajaran aktif.")
            return redirect("core:archive")

        try:
            total = bulk_create_archive(tahun_aktif)
            messages.success(
                request,
                f"Berhasil mengarsipkan {total} data penilaian untuk {tahun_aktif}. "
                f"Tahun ajaran {tahun_aktif} kini non-aktif.",
            )
        except Exception as e:
            messages.error(request, f"Gagal membuat arsip: {str(e)}")

        return redirect("core:archive")


class ArchiveDetailView(LoginRequiredMixin, View):
    def get(self, request):
        tahun_ajaran = request.GET.get("tahun_ajaran")
        semester = request.GET.get("semester")
        if not tahun_ajaran or not semester:
            return JsonResponse({"error": "Parameter tidak lengkap."}, status=400)

        archives = Archive.objects.filter(
            tahun_ajaran=tahun_ajaran, semester=semester
        ).order_by("mainkelas", "subkelas", "nama_lengkap")

        data = [
            {
                "nisn": a.nisn,
                "nama_lengkap": a.nama_lengkap,
                "mainkelas": a.mainkelas,
                "subkelas": a.subkelas,
                "gender": a.gender,
                "p1": a.p1,
                "p2": a.p2,
                "p3": a.p3,
                "p4": a.p4,
                "p5": a.p5,
                "k1": a.k1,
                "k2": a.k2,
                "k3": a.k3,
                "midtest": a.midtest,
                "finaltest": a.finaltest,
                "rata_pengetahuan": a.rata_pengetahuan,
                "rata_keterampilan": a.rata_keterampilan,
                "nilai_raport": a.nilai_raport,
            }
            for a in archives
        ]
        return JsonResponse({"data": data})


class ArchiveExportView(LoginRequiredMixin, View):
    def get(self, request):
        tahun_ajaran = request.GET.get("tahun_ajaran")
        semester = request.GET.get("semester")
        if not tahun_ajaran or not semester:
            return JsonResponse({"error": "Parameter tidak lengkap."}, status=400)

        qs = Archive.objects.filter(tahun_ajaran=tahun_ajaran, semester=semester)
        if not qs.exists():
            messages.error(request, "Batch arsip tidak ditemukan.")
            return redirect("core:archive")

        return export_archives_to_excel(qs)
