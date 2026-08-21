"""Views for Student Timeline and PDF report."""

import json
import logging
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.template.loader import get_template
from django.views import View

# pyrefly: ignore [missing-import]
from xhtml2pdf import pisa
from core.models.base import BaseConfig
from core.models.student import Student
from core.utilities.timeline import get_student_timeline

logger = logging.getLogger(__name__)


class TimelineView(LoginRequiredMixin, View):
    template_name = "core/timeline.html"

    def get(self, request):
        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )
        students_json = json.dumps(
            [
                {
                    "id": s.id,
                    "nisn": s.nisn,
                    "mainkelas": s.mainkelas,
                    "subkelas": s.subkelas,
                    "nama_lengkap": s.nama_lengkap,
                    "gender": s.get_gender_display(),
                    "foto_url": s.foto.url if s.foto else None,
                }
                for s in students
            ]
        )
        return render(
            request,
            self.template_name,
            {
                "students_json": students_json,
                "total_count": students.count(),
            },
        )


class StudentDetailView(LoginRequiredMixin, View):
    template_name = "core/timeline/detail.html"

    def get(self, request, student_id):
        data = get_student_timeline(student_id)
        if not data:
            messages.error(request, "Siswa tidak ditemukan.")
            return redirect("core:timeline")
        return render(
            request,
            self.template_name,
            {
                "data": data,
                "data_json": json.dumps(data),
            },
        )


class StudentPDFView(LoginRequiredMixin, View):
    template_name = "core/timeline/pdf.html"

    def get(self, request, student_id):
        data = get_student_timeline(student_id)
        if not data:
            messages.error(request, "Siswa tidak ditemukan.")
            return redirect("core:timeline")

        try:
            config = BaseConfig.get_solo()
        except Exception:
            config = {"nama_aplikasi": "SmartSchool"}

        foto_abs = None
        if data["student"]["foto_url"]:
            foto_abs = request.build_absolute_uri(data["student"]["foto_url"])

        context = {
            "data": data,
            "config": config,
            "foto_abs": foto_abs,
            "request": request,
        }

        html = get_template(self.template_name).render(context)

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
