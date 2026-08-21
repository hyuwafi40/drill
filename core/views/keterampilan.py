import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from core.models.assessment import Keterampilan
from core.models.maindata import MataPelajaran, TahunAjaran
from core.models.student import Student
from core.utilities.signals import update_or_create_raport


class KeterampilanView(LoginRequiredMixin, View):
    template_name = "core/keterampilan.html"

    def get(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        if not tahun_aktif:
            messages.error(request, "Tidak ada tahun ajaran aktif.")
            return render(
                request, self.template_name, {"error": True, "is_empty": False}
            )

        if not Keterampilan.objects.filter(tahun_ajaran=tahun_aktif).exists():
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
        keterampilan_qs = Keterampilan.objects.filter(
            mapel=mapel_terpilih, tahun_ajaran=tahun_aktif
        )

        keterampilan_dict = {}
        for k in keterampilan_qs:
            key = (k.student_id, k.type)
            keterampilan_dict[key] = {
                "id": k.id,
                "score": k.score,
                "deskripsi": k.deskripsi or "belum di isi",
            }

        rows = []
        types = ["K1", "K2", "K3"]
        for s in students:
            row = {
                "student_id": s.id,
                "nisn": s.nisn,
                "mainkelas": s.mainkelas,
                "subkelas": s.subkelas,
                "nama_lengkap": s.nama_lengkap,
            }
            for t in types:
                key = (s.id, t)
                entry = keterampilan_dict.get(key)
                if entry:
                    row[t] = {
                        "id": entry["id"],
                        "score": entry["score"],
                        "deskripsi": entry["deskripsi"],
                    }
                else:
                    row[t] = None
            rows.append(row)

        deskripsi_global = {}
        for t in types:
            sample = keterampilan_qs.filter(type=t).first()
            deskripsi_global[t] = (
                sample.deskripsi if sample and sample.deskripsi else "belum di isi"
            )

        context = {
            "tahun_aktif": tahun_aktif,
            "mapel_list": mapel_list,
            "mapel_terpilih": mapel_terpilih,
            "rows": rows,
            "deskripsi_global": deskripsi_global,
            "data_json": json.dumps(rows),
            "deskripsi_json": json.dumps(deskripsi_global),
        }
        return render(request, self.template_name, context)

    def post(self, request):
        action = request.POST.get("action")
        if action == "bulk_update_score":
            return self._bulk_update_score(request)
        elif action == "bulk_update_deskripsi":
            return self._bulk_update_deskripsi(request)
        else:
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
                        obj = Keterampilan.objects.get(pk=obj_id)
                        obj.score = max(0, min(100, int(score)))
                        obj.save()
                        updated_combinations.add((obj.student_id, obj.mapel_id))
                    except Keterampilan.DoesNotExist:
                        continue

                for student_id, mapel_id in updated_combinations:
                    update_or_create_raport(
                        Student.objects.get(pk=student_id),
                        MataPelajaran.objects.get(pk=mapel_id),
                        TahunAjaran.objects.filter(is_active=True).first(),
                    )
        except Exception as e:
            return JsonResponse(
                {"success": False, "message": f"Gagal memperbarui: {str(e)}"},
                status=500,
            )

        messages.success(request, f"{len(data)} skor keterampilan berhasil diperbarui.")
        return JsonResponse(
            {"success": True, "message": f"{len(data)} skor diperbarui."}
        )

    def _bulk_update_deskripsi(self, request):
        tipe = request.POST.get("tipe")
        deskripsi = request.POST.get("deskripsi", "").strip()
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        mapel_id = request.GET.get("mapel_id")

        if not tipe or not deskripsi or not mapel_id:
            return JsonResponse(
                {"success": False, "message": "Data tidak lengkap."}, status=400
            )

        try:
            mapel = MataPelajaran.objects.get(pk=mapel_id)
        except MataPelajaran.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Mapel tidak valid."}, status=400
            )

        count = Keterampilan.objects.filter(
            mapel=mapel, tahun_ajaran=tahun_aktif, type=tipe
        ).update(deskripsi=deskripsi)

        messages.success(
            request, f"Deskripsi {tipe} ({count} record) berhasil diperbarui."
        )
        return JsonResponse(
            {
                "success": True,
                "message": f"Deskripsi {tipe} diperbarui ({count} record).",
            }
        )
