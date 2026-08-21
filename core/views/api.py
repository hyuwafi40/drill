from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import JsonResponse
from django.views import View
from core.models.student import Student


class SearchView(LoginRequiredMixin, View):
    def get(self, request):
        query = request.GET.get("q", "").strip()
        if not query or len(query) < 2:
            return JsonResponse({"results": []})

        students = Student.objects.filter(
            Q(nisn__icontains=query) | Q(nama_lengkap__icontains=query)
        ).order_by("nama_lengkap")[:10]

        results = [
            {
                "id": s.id,
                "nisn": s.nisn,
                "nama_lengkap": s.nama_lengkap,
                "mainkelas": s.mainkelas,
                "subkelas": s.subkelas,
                "foto_url": s.foto.url if s.foto else None,
            }
            for s in students
        ]
        return JsonResponse({"results": results})
