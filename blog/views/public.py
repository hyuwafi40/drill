import json
import logging
from django.contrib import messages
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect
from django.template.loader import get_template
from django.views import View

# pyrefly: ignore [missing-import]
from xhtml2pdf import pisa
from core.models.student import Student
from core.models.base import BaseConfig
from core.utilities.timeline import get_student_timeline

logger = logging.getLogger(__name__)


class SearchStudentView(View):
    template_name = "blog/search_student.html"

    def get(self, request):
        query = request.GET.get("q", "").strip()
        results = []
        if len(query) >= 2:
            from django.db.models import Q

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
        return render(
            request,
            self.template_name,
            {
                "query": query,
                "results": results,
            },
        )


class StudentPublicDetailView(View):
    template_name = "blog/student_detail.html"

    def get(self, request, student_id):
        data = get_student_timeline(student_id)
        if not data:
            messages.error(request, "Siswa tidak ditemukan.")
            return redirect("blog:search_student")
        return render(
            request,
            self.template_name,
            {
                "data": data,
                "data_json": json.dumps(data),
            },
        )


class StudentPublicPDFView(View):
    template_name = "blog/student_pdf.html"

    def get(self, request, student_id):
        data = get_student_timeline(student_id)
        if not data:
            messages.error(request, "Siswa tidak ditemukan.")
            return redirect("blog:search_student")

        try:
            config = BaseConfig.get_solo()
        except Exception:
            config = {"nama_aplikasi": "SmartSchool"}

        foto_abs = None
        if data["student"]["foto_url"]:
            foto_abs = request.build_absolute_uri(data["student"]["foto_url"])

        html = get_template(self.template_name).render(
            {
                "data": data,
                "foto_abs": foto_abs,
                "config": config,
            }
        )

        response = HttpResponse(content_type="application/pdf")
        filename = f"rapor_{data['student']['nama_lengkap'].replace(' ', '_')}.pdf"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        pisa_status = pisa.CreatePDF(html, dest=response)
        if pisa_status.err:
            logger.error(
                f"PDF generation failed for student {student_id}: {pisa_status.err}"
            )
            return HttpResponse("Gagal membuat PDF", status=500)
        return response
