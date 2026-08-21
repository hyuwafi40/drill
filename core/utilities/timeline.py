"""Utilities to gather student timeline data."""

from django.db.models import Avg
from core.models.assessment import Pengetahuan, Keterampilan, Midtest, Finaltest, Raport
from core.models.student import Student
from core.utilities.constants import PENGETAHUAN_TYPE_CHOICES, KETERAMPILAN_TYPE_CHOICES


def get_student_timeline(student_id):
    """Return a dictionary with student info and assessment timeline."""
    try:
        student = Student.objects.get(pk=student_id)
    except Student.DoesNotExist:
        return None

    raports = (
        Raport.objects.filter(student=student)
        .select_related("mapel", "tahun_ajaran")
        .order_by("-tahun_ajaran__tahun_mulai", "-tahun_ajaran__semester")
    )

    # Pre-fetch all assessment data for this student
    pengetahuan_qs = Pengetahuan.objects.filter(student=student).values(
        "mapel_id", "tahun_ajaran_id", "type", "score", "deskripsi"
    )
    pen_dict = {}
    for p in pengetahuan_qs:
        key = (p["mapel_id"], p["tahun_ajaran_id"])
        pen_dict.setdefault(key, {})[p["type"]] = {
            "score": p["score"],
            "deskripsi": p["deskripsi"] or "belum di isi",
        }

    keterampilan_qs = Keterampilan.objects.filter(student=student).values(
        "mapel_id", "tahun_ajaran_id", "type", "score", "deskripsi"
    )
    ket_dict = {}
    for k in keterampilan_qs:
        key = (k["mapel_id"], k["tahun_ajaran_id"])
        ket_dict.setdefault(key, {})[k["type"]] = {
            "score": k["score"],
            "deskripsi": k["deskripsi"] or "belum di isi",
        }

    midtest_qs = Midtest.objects.filter(student=student).values(
        "mapel_id", "tahun_ajaran_id", "score"
    )
    mid_dict = {}
    for m in midtest_qs:
        mid_dict[(m["mapel_id"], m["tahun_ajaran_id"])] = m["score"]

    finaltest_qs = Finaltest.objects.filter(student=student).values(
        "mapel_id", "tahun_ajaran_id", "score"
    )
    final_dict = {}
    for f in finaltest_qs:
        final_dict[(f["mapel_id"], f["tahun_ajaran_id"])] = f["score"]

    pengetahuan_types = [t[0] for t in PENGETAHUAN_TYPE_CHOICES]
    keterampilan_types = [t[0] for t in KETERAMPILAN_TYPE_CHOICES]

    timeline_data = []
    for raport in raports:
        mapel_id = raport.mapel_id
        tahun_ajaran_id = raport.tahun_ajaran_id
        key = (mapel_id, tahun_ajaran_id)

        # Pengetahuan detail
        p_detail = pen_dict.get(key, {})
        p_scores = [p_detail.get(t, {}).get("score", 0) for t in pengetahuan_types]
        p_avg = round(sum(p_scores) / 5) if p_scores else 0

        # Keterampilan detail
        k_detail = ket_dict.get(key, {})
        k_scores = [k_detail.get(t, {}).get("score", 0) for t in keterampilan_types]
        k_avg = round(sum(k_scores) / 3) if k_scores else 0

        mid_score = mid_dict.get(key, 0)
        final_score = final_dict.get(key, 0)

        timeline_data.append(
            {
                "tahun_ajaran": f"{raport.tahun_ajaran.tahun_mulai}/{raport.tahun_ajaran.tahun_selesai} {raport.tahun_ajaran.semester}",
                "tahun_ajaran_id": raport.tahun_ajaran_id,
                "mapel_id": raport.mapel_id,
                "mapel_nama": raport.mapel.nama,
                "mapel_kode": raport.mapel.kode,
                "pengetahuan": {
                    "rata_rata": p_avg,
                    "detail": {
                        t: p_detail.get(t, {"score": 0, "deskripsi": "belum di isi"})
                        for t in pengetahuan_types
                    },
                },
                "keterampilan": {
                    "rata_rata": k_avg,
                    "detail": {
                        t: k_detail.get(t, {"score": 0, "deskripsi": "belum di isi"})
                        for t in keterampilan_types
                    },
                },
                "midtest": mid_score,
                "finaltest": final_score,
                "nilai_akhir": raport.score,
            }
        )

    result = {
        "student": {
            "id": student.id,
            "nisn": student.nisn,
            "mainkelas": student.mainkelas,
            "subkelas": student.subkelas,
            "nama_lengkap": student.nama_lengkap,
            "gender": student.get_gender_display(),
            "foto_url": student.foto.url if student.foto else None,
        },
        "timeline": timeline_data,
    }
    return result
