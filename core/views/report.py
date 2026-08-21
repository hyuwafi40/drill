from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.shortcuts import render
from django.views import View
from core.models.assessment import Raport
from core.models.maindata import MataPelajaran, TahunAjaran
from core.models.student import Student
from core.utilities.report import build_report_rows, export_raport_to_excel


class ReportView(LoginRequiredMixin, View):
    template_name = "core/report.html"

    def get(self, request):
        tahun_list = TahunAjaran.objects.all().order_by("-tahun_mulai")
        mapel_list = MataPelajaran.objects.all().order_by("kode")
        mainkelas_list = (
            Student.objects.values_list("mainkelas", flat=True)
            .distinct()
            .order_by("mainkelas")
        )
        tahun_ajaran = request.GET.get("tahun_ajaran", "")
        mapel = request.GET.get("mapel", "")
        mainkelas = request.GET.get("mainkelas", "")
        subkelas = request.GET.get("subkelas", "")
        if mainkelas:
            subkelas_list = (
                Student.objects.filter(mainkelas=mainkelas)
                .values_list("subkelas", flat=True)
                .distinct()
                .order_by("subkelas")
            )
        else:
            subkelas_list = (
                Student.objects.values_list("subkelas", flat=True)
                .distinct()
                .order_by("subkelas")
            )

        raports = Raport.objects.select_related(
            "student", "mapel", "tahun_ajaran"
        ).order_by("student__mainkelas", "student__subkelas", "student__nama_lengkap")

        if tahun_ajaran:
            raports = raports.filter(tahun_ajaran_id=tahun_ajaran)
        if mapel:
            raports = raports.filter(mapel_id=mapel)
        if mainkelas:
            raports = raports.filter(student__mainkelas=mainkelas)
        if subkelas:
            raports = raports.filter(student__subkelas=subkelas)

        paginator = Paginator(raports, 25)
        page_number = request.GET.get("page", 1)
        page_obj = paginator.get_page(page_number)

        context = {
            "tahun_list": tahun_list,
            "mapel_list": mapel_list,
            "mainkelas_list": mainkelas_list,
            "subkelas_list": subkelas_list,
            "selected_tahun_ajaran": tahun_ajaran,
            "selected_mapel": mapel,
            "selected_mainkelas": mainkelas,
            "selected_subkelas": subkelas,
            "page_obj": page_obj,
            "total_count": paginator.count,
        }
        return render(request, self.template_name, context)


class ReportExportView(LoginRequiredMixin, View):
    def get(self, request):
        tahun_ajaran = request.GET.get("tahun_ajaran", "")
        mapel = request.GET.get("mapel", "")
        mainkelas = request.GET.get("mainkelas", "")
        subkelas = request.GET.get("subkelas", "")
        if not tahun_ajaran or not mapel or not mainkelas:
            messages.error(
                request,
                "Harap pilih Tahun Ajaran, Mata Pelajaran, dan Main Kelas untuk mengexport.",
            )
            return render(request, "core/report.html", {"total_count": 0})

        try:
            tahun = TahunAjaran.objects.get(pk=tahun_ajaran)
        except TahunAjaran.DoesNotExist:
            messages.error(request, "Tahun Ajaran tidak valid.")
            return render(request, "core/report.html", {"total_count": 0})

        try:
            mapel_obj = MataPelajaran.objects.get(pk=mapel)
        except MataPelajaran.DoesNotExist:
            messages.error(request, "Mata Pelajaran tidak valid.")
            return render(request, "core/report.html", {"total_count": 0})

        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )
        if mainkelas:
            students = students.filter(mainkelas=mainkelas)
        if subkelas:
            students = students.filter(subkelas=subkelas)

        if not students.exists():
            messages.warning(request, "Tidak ada siswa untuk filter tersebut.")
            return render(request, "core/report.html", {"total_count": 0})

        rows = build_report_rows(tahun, mapel_obj, students)
        if not rows:
            messages.warning(request, "Tidak ada data penilaian untuk kombinasi ini.")
            return render(request, "core/report.html", {"total_count": 0})

        sheet_name = (
            f"{tahun.tahun_mulai}-{tahun.tahun_selesai} {tahun.semester} - {mainkelas}"
        )
        sheet_name = sheet_name.replace("/", "-").replace(" ", "_")

        return export_raport_to_excel(rows, sheet_name)
