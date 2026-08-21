from django.db import transaction
from django.http import HttpResponse
from openpyxl import Workbook
from core.models.assessment import Pengetahuan, Keterampilan, Midtest, Finaltest, Raport
from core.models.maindata import MataPelajaran, TahunAjaran
from core.models.student import Student
from core.models.archive import Archive
from core.utilities.constants import PENGETAHUAN_TYPE_CHOICES, KETERAMPILAN_TYPE_CHOICES


def _get_skor_or_default(qs, tipe):
    item = qs.filter(type=tipe).first()
    if item:
        return item.score, item.deskripsi or "belum di isi"
    return 0, "belum di isi"


def bulk_create_archive(tahun_ajaran):
    students = Student.objects.all()
    mapels = MataPelajaran.objects.all()

    pengetahuan_types = [t[0] for t in PENGETAHUAN_TYPE_CHOICES]
    keterampilan_types = [t[0] for t in KETERAMPILAN_TYPE_CHOICES]

    archive_objects = []

    with transaction.atomic():
        for student in students:
            for mapel in mapels:
                pengetahuans = Pengetahuan.objects.filter(
                    student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
                )
                p_scores = {}
                p_desk = {}
                for t in pengetahuan_types:
                    score, desk = _get_skor_or_default(pengetahuans, t)
                    p_scores[t] = score
                    p_desk[t] = desk

                keterampilans = Keterampilan.objects.filter(
                    student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
                )
                k_scores = {}
                k_desk = {}
                for t in keterampilan_types:
                    score, desk = _get_skor_or_default(keterampilans, t)
                    k_scores[t] = score
                    k_desk[t] = desk

                try:
                    midtest = Midtest.objects.get(
                        student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
                    )
                    mid_score = midtest.score
                except Midtest.DoesNotExist:
                    mid_score = 0

                try:
                    finaltest = Finaltest.objects.get(
                        student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
                    )
                    final_score = finaltest.score
                except Finaltest.DoesNotExist:
                    final_score = 0

                rata_pengetahuan = round(sum(p_scores.values()) / 5)
                rata_keterampilan = round(sum(k_scores.values()) / 3)

                try:
                    raport = Raport.objects.get(
                        student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
                    )
                    nilai_raport = raport.score
                except Raport.DoesNotExist:
                    nilai_raport = round(
                        (2 * rata_pengetahuan + mid_score + final_score) / 4
                    )

                archive_objects.append(
                    Archive(
                        tahun_ajaran=f"{tahun_ajaran.tahun_mulai}/{tahun_ajaran.tahun_selesai}",
                        semester=tahun_ajaran.semester,
                        mainkelas=student.mainkelas,
                        subkelas=student.subkelas,
                        nisn=student.nisn,
                        nama_lengkap=student.nama_lengkap,
                        gender=student.gender,
                        p1=p_scores.get("P1", 0),
                        p1_deskripsi=p_desk.get("P1", "belum di isi"),
                        p2=p_scores.get("P2", 0),
                        p2_deskripsi=p_desk.get("P2", "belum di isi"),
                        p3=p_scores.get("P3", 0),
                        p3_deskripsi=p_desk.get("P3", "belum di isi"),
                        p4=p_scores.get("P4", 0),
                        p4_deskripsi=p_desk.get("P4", "belum di isi"),
                        p5=p_scores.get("P5", 0),
                        p5_deskripsi=p_desk.get("P5", "belum di isi"),
                        k1=k_scores.get("K1", 0),
                        k1_deskripsi=k_desk.get("K1", "belum di isi"),
                        k2=k_scores.get("K2", 0),
                        k2_deskripsi=k_desk.get("K2", "belum di isi"),
                        k3=k_scores.get("K3", 0),
                        k3_deskripsi=k_desk.get("K3", "belum di isi"),
                        midtest=mid_score,
                        finaltest=final_score,
                        rata_pengetahuan=rata_pengetahuan,
                        rata_keterampilan=rata_keterampilan,
                        nilai_raport=nilai_raport,
                    )
                )

        if archive_objects:
            Archive.objects.bulk_create(archive_objects)

        tahun_ajaran.is_active = False
        tahun_ajaran.save()

    return len(archive_objects)


def export_archives_to_excel(archives_queryset):
    wb = Workbook()
    ws = wb.active
    ws.title = "Archive"

    headers = [
        "Tahun Ajaran",
        "Semester",
        "Main Kelas",
        "Sub Kelas",
        "NISN",
        "Nama Lengkap",
        "Gender",
        "P1",
        "P1 Deskripsi",
        "P2",
        "P2 Deskripsi",
        "P3",
        "P3 Deskripsi",
        "P4",
        "P4 Deskripsi",
        "P5",
        "P5 Deskripsi",
        "K1",
        "K1 Deskripsi",
        "K2",
        "K2 Deskripsi",
        "K3",
        "K3 Deskripsi",
        "Midtest",
        "Finaltest",
        "Rata Pengetahuan",
        "Rata Keterampilan",
        "Nilai Raport",
    ]
    ws.append(headers)

    for a in archives_queryset:
        ws.append(
            [
                a.tahun_ajaran,
                a.semester,
                a.mainkelas,
                a.subkelas,
                a.nisn,
                a.nama_lengkap,
                a.gender,
                a.p1,
                a.p1_deskripsi,
                a.p2,
                a.p2_deskripsi,
                a.p3,
                a.p3_deskripsi,
                a.p4,
                a.p4_deskripsi,
                a.p5,
                a.p5_deskripsi,
                a.k1,
                a.k1_deskripsi,
                a.k2,
                a.k2_deskripsi,
                a.k3,
                a.k3_deskripsi,
                a.midtest,
                a.finaltest,
                a.rata_pengetahuan,
                a.rata_keterampilan,
                a.nilai_raport,
            ]
        )

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=archive_batch.xlsx"
    wb.save(response)
    return response
