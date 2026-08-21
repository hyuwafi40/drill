import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from core.models.assessment import Midtest
from core.models.maindata import MataPelajaran, TahunAjaran
from core.models.student import Student
from core.utilities.signals import update_or_create_raport


class MidtestView(LoginRequiredMixin, View):
    template_name = "core/midtest.html"

    def get(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        if not tahun_aktif:
            messages.error(request, "Tidak ada tahun ajaran aktif.")
            return render(
                request, self.template_name, {"error": True, "is_empty": False}
            )

        if not Midtest.objects.filter(tahun_ajaran=tahun_aktif).exists():
            return render(
                request,
                self.template_name,
                {
                    "error": False,
                    "is_empty": True,
                    "tahun_aktif": tahun_aktif,
                },
            )

        mapel_list = MataPelajaran.objects.all().order_by("kode")
        mapel_id = request.GET.get("mapel_id")
        mapel_terpilih = None
        if mapel_id:
            try:
                mapel_terpilih = MataPelajaran.objects.get(pk=mapel_id)
            except MataPelajaran.DoesNotExist:
                mapel_terpilih = mapel_list.first() if mapel_list.exists() else None
        else:
            mapel_terpilih = mapel_list.first() if mapel_list.exists() else None

        if not mapel_terpilih:
            messages.warning(
                request, "Belum ada mata pelajaran. Silakan tambahkan terlebih dahulu."
            )
            return render(request, self.template_name, {"error": True})

        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )
        midtest_qs = Midtest.objects.filter(
            mapel=mapel_terpilih, tahun_ajaran=tahun_aktif
        )

        midtest_dict = {}
        for m in midtest_qs:
            midtest_dict[m.student_id] = {"id": m.id, "score": m.score}

        rows = []
        for s in students:
            entry = midtest_dict.get(s.id)
            row = {
                "student_id": s.id,
                "nisn": s.nisn,
                "mainkelas": s.mainkelas,
                "subkelas": s.subkelas,
                "nama_lengkap": s.nama_lengkap,
                "midtest": (
                    {"id": entry["id"], "score": entry["score"]} if entry else None
                ),
            }
            rows.append(row)

        context = {
            "tahun_aktif": tahun_aktif,
            "mapel_list": mapel_list,
            "mapel_terpilih": mapel_terpilih,
            "rows": rows,
            "data_json": json.dumps(rows),
        }
        return render(request, self.template_name, context)

    def post(self, request):
        action = request.POST.get("action")
        if action == "bulk_update_score":
            return self._bulk_update_score(request)
        return JsonResponse(
            {"success": False, "message": "Invalid action."}, status=400
        )

    def _bulk_update_score(self, request):
        try:
            data = json.loads(request.POST.get("data", "[]"))
        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "message": "Data tidak valid."}, status=400
            )

        updated_combinations = set()
        try:
            with transaction.atomic():
                for item in data:
                    obj_id = item.get("id")
                    score = item.get("score")
                    if not obj_id or score is None:
                        continue
                    try:
                        obj = Midtest.objects.get(pk=obj_id)
                        obj.score = max(0, min(100, int(score)))
                        obj.save()
                        updated_combinations.add((obj.student_id, obj.mapel_id))
                    except Midtest.DoesNotExist:
                        continue

                tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
                for student_id, mapel_id in updated_combinations:
                    update_or_create_raport(
                        Student.objects.get(pk=student_id),
                        MataPelajaran.objects.get(pk=mapel_id),
                        tahun_aktif,
                    )
        except Exception as e:
            return JsonResponse(
                {"success": False, "message": f"Gagal memperbarui: {str(e)}"},
                status=500,
            )

        messages.success(request, f"{len(data)} skor midtest berhasil diperbarui.")
        return JsonResponse(
            {"success": True, "message": f"{len(data)} skor diperbarui."}
        )
