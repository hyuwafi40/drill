import json
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views import View
from django.views.generic import TemplateView
from core.forms.mapel import MapelForm
from core.models.maindata import MataPelajaran


class MapelView(LoginRequiredMixin, TemplateView):
    template_name = "core/mapel.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        mapel_list = MataPelajaran.objects.all().order_by("kode")
        context["mapel_list"] = mapel_list
        context["mapel_json"] = json.dumps(
            [
                {
                    "id": m.id,
                    "kode": m.kode,
                    "nama": m.nama,
                }
                for m in mapel_list
            ]
        )
        return context


class MapelActionView(LoginRequiredMixin, View):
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
        form = MapelForm(data.get("fields", {}))
        if form.is_valid():
            obj = form.save()
            messages.success(
                self.request, f"Mata pelajaran {obj} berhasil ditambahkan."
            )
            return JsonResponse({"success": True, "message": "Data berhasil disimpan."})
        return JsonResponse({"success": False, "errors": form.errors}, status=422)

    def _update(self, data):
        obj_id = data.get("id")
        try:
            obj = MataPelajaran.objects.get(pk=obj_id)
        except MataPelajaran.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Data tidak ditemukan."}, status=404
            )

        form = MapelForm(data.get("fields", {}), instance=obj)
        if form.is_valid():
            form.save()
            messages.success(self.request, f"Mata pelajaran {obj} berhasil diperbarui.")
            return JsonResponse(
                {"success": True, "message": "Data berhasil diperbarui."}
            )
        return JsonResponse({"success": False, "errors": form.errors}, status=422)

    def _delete(self, data):
        obj_id = data.get("id")
        try:
            obj = MataPelajaran.objects.get(pk=obj_id)
        except MataPelajaran.DoesNotExist:
            return JsonResponse(
                {"success": False, "message": "Data tidak ditemukan."}, status=404
            )
        nama = str(obj)
        obj.delete()
        messages.success(self.request, f"Mata pelajaran {nama} berhasil dihapus.")
        return JsonResponse({"success": True, "message": "Data berhasil dihapus."})
