import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import JsonResponse
from django.views import View
from django.views.generic import TemplateView
from core.forms.student import StudentForm
from core.models.student import Student
from core.utilities.resources import (
    export_students_to_excel,
    import_students_from_excel,
)


class StudentView(LoginRequiredMixin, TemplateView):
    template_name = "core/student.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )
        context["students"] = students
        context["students_json"] = json.dumps(
            [
                {
                    "id": s.id,
                    "nisn": s.nisn,
                    "mainkelas": s.mainkelas,
                    "subkelas": s.subkelas,
                    "nama_lengkap": s.nama_lengkap,
                    "gender": s.gender,
                    "foto_url": s.foto.url if s.foto else None,
                }
                for s in students
            ]
        )
        return context


class StudentActionView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        if action not in ("create", "update", "delete"):
            return JsonResponse(
                {"success": False, "message": "Invalid action."}, status=400
            )

        if action == "create":
            return self._create(request)
        elif action == "update":
            return self._update(request)
        else:
            return self._delete(request)

    def _create(self, request):
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save()
            messages.success(request, f"Siswa {obj.nama_lengkap} berhasil ditambahkan.")
            return JsonResponse({"success": True, "message": "Data berhasil disimpan."})
        return JsonResponse({"success": False, "errors": form.errors}, status=422)

    def _update(self, request):
        obj_id = request.POST.get("id")
        try:
            obj = Student.objects.get(pk=obj_id)
        except Student.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Data tidak ditemukan."}, status=404
            )

        form = StudentForm(request.POST, request.FILES, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f"Siswa {obj.nama_lengkap} berhasil diperbarui.")
            return JsonResponse(
                {"success": True, "message": "Data berhasil diperbarui."}
            )
        return JsonResponse({"success": False, "errors": form.errors}, status=422)

    def _delete(self, request):
        obj_id = request.POST.get("id")
        try:
            obj = Student.objects.get(pk=obj_id)
        except Student.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Data tidak ditemukan."}, status=404
            )
        nama = obj.nama_lengkap
        obj.delete()
        messages.success(request, f"Siswa {nama} berhasil dihapus.")
        return JsonResponse({"success": True, "message": "Data berhasil dihapus."})


class StudentExportView(LoginRequiredMixin, View):
    def get(self, request):
        return export_students_to_excel()


class StudentImportView(LoginRequiredMixin, View):
    def post(self, request):
        file = request.FILES.get("file")
        if not file:
            return JsonResponse(
                {"success": False, "message": "File tidak ditemukan."}, status=400
            )
        if not file.name.endswith(".xlsx"):
            return JsonResponse(
                {"success": False, "message": "Hanya file .xlsx yang diizinkan."},
                status=400,
            )

        students_data, errors = import_students_from_excel(file)
        if errors:
            msg = errors if isinstance(errors, str) else "; ".join(errors)
            return JsonResponse({"success": False, "message": msg}, status=400)

        try:
            with transaction.atomic():
                for student in students_data:
                    Student.objects.update_or_create(
                        nisn=student.nisn,
                        defaults={
                            "nama_lengkap": student.nama_lengkap,
                            "mainkelas": student.mainkelas,
                            "subkelas": student.subkelas,
                            "gender": student.gender,
                        },
                    )
        except Exception as e:
            return JsonResponse(
                {"success": False, "message": f"Gagal menyimpan: {e}"}, status=500
            )

        messages.success(request, f"Berhasil mengimpor {len(students_data)} siswa.")
        return JsonResponse(
            {
                "success": True,
                "message": f"{len(students_data)} siswa berhasil diimpor.",
            }
        )
