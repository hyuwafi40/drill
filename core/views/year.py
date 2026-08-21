import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View
from django.views.generic import TemplateView
from core.forms.year import TahunAjaranForm
from core.models.maindata import TahunAjaran


class YearView(LoginRequiredMixin, TemplateView):
    template_name = "core/year.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        years = TahunAjaran.objects.all().order_by("-tahun_mulai")
        context["years"] = years
        context["years_json"] = json.dumps(
            [
                {
                    "id": y.id,
                    "tahun_mulai": y.tahun_mulai,
                    "tahun_selesai": y.tahun_selesai,
                    "semester": y.semester,
                    "is_active": y.is_active,
                }
                for y in years
            ]
        )
        return context


class YearActionView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "message": "Invalid JSON."}, status=400
            )

        action = data.get("action")
        if action not in ("create", "update", "delete"):
            return JsonResponse(
                {"success": False, "message": "Invalid action."}, status=400
            )

        if action == "create":
            return self._create(data)
        elif action == "update":
            return self._update(data)
        else:
            return self._delete(data)

    def _create(self, data):
        form = TahunAjaranForm(data.get("fields", {}))
        if form.is_valid():
            obj = form.save()
            messages.success(self.request, f"Tahun ajaran {obj} berhasil ditambahkan.")
            return JsonResponse({"success": True, "message": "Data berhasil disimpan."})
        return JsonResponse({"success": False, "errors": form.errors}, status=422)

    def _update(self, data):
        obj_id = data.get("id")
        try:
            obj = TahunAjaran.objects.get(pk=obj_id)
        except TahunAjaran.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Data tidak ditemukan."}, status=404
            )

        form = TahunAjaranForm(data.get("fields", {}), instance=obj)
        if form.is_valid():
            form.save()
            messages.success(self.request, f"Tahun ajaran {obj} berhasil diperbarui.")
            return JsonResponse(
                {"success": True, "message": "Data berhasil diperbarui."}
            )
        return JsonResponse({"success": False, "errors": form.errors}, status=422)

    def _delete(self, data):
        obj_id = data.get("id")
        try:
            obj = TahunAjaran.objects.get(pk=obj_id)
        except TahunAjaran.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Data tidak ditemukan."}, status=404
            )
        nama = str(obj)
        obj.delete()
        messages.success(self.request, f"Tahun ajaran {nama} berhasil dihapus.")
        return JsonResponse({"success": True, "message": "Data berhasil dihapus."})
