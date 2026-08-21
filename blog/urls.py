from django.urls import path
from blog.views import (
    IndexView,
    SearchStudentView,
    StudentPublicDetailView,
    StudentPublicPDFView,
    PengetahuanListView,
    KeterampilanListView,
    MidtestListView,
    FinaltestListView,
    ProgramView,
)

app_name = "blog"

urlpatterns = [
    path("", IndexView.as_view(), name="index"),
    path("cari/", SearchStudentView.as_view(), name="search_student"),
    path("siswa/<int:student_id>/",StudentPublicDetailView.as_view(), name="student_detail"),
    path("siswa/<int:student_id>/pdf/",StudentPublicPDFView.as_view(), name="student_pdf"),
    path("pengetahuan/", PengetahuanListView.as_view(), name="pengetahuan"),
    path("keterampilan/", KeterampilanListView.as_view(), name="keterampilan"),
    path("midtest/", MidtestListView.as_view(), name="midtest"),
    path("finaltest/", FinaltestListView.as_view(), name="finaltest"),
    path("program/", ProgramView.as_view(), name="program"),
]
