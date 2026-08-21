from django.http import HttpResponse
from openpyxl import Workbook
from core.models.assessment import Pengetahuan, Keterampilan, Midtest, Finaltest
from core.utilities.constants import PENGETAHUAN_TYPE_CHOICES, KETERAMPILAN_TYPE_CHOICES


def _get_skor_or_default(qs, tipe):
    item = qs.filter(type=tipe).first()
    if item:
        return item.score, item.deskripsi or "belum di isi"
    return 0, "belum di isi"


def build_report_rows(tahun_ajaran, mapel, students=None):
    if students is None:
        from core.models.student import Student

        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )
    pengetahuan_qs = Pengetahuan.objects.filter(mapel=mapel, tahun_ajaran=tahun_ajaran)
    pen_dict = {}
    for p in pengetahuan_qs:
        pen_dict.setdefault(p.student_id, {})[p.type] = {
            "score": p.score,
            "deskripsi": p.deskripsi or "belum di isi",
        }

    keterampilan_qs = Keterampilan.objects.filter(
        mapel=mapel, tahun_ajaran=tahun_ajaran
    )
    ket_dict = {}
    for k in keterampilan_qs:
        ket_dict.setdefault(k.student_id, {})[k.type] = {
            "score": k.score,
            "deskripsi": k.deskripsi or "belum di isi",
        }

    midtest_qs = Midtest.objects.filter(mapel=mapel, tahun_ajaran=tahun_ajaran)
    mid_dict = {m.student_id: m.score for m in midtest_qs}

    finaltest_qs = Finaltest.objects.filter(mapel=mapel, tahun_ajaran=tahun_ajaran)
    final_dict = {f.student_id: f.score for f in finaltest_qs}

    pengetahuan_types = [t[0] for t in PENGETAHUAN_TYPE_CHOICES]
    keterampilan_types = [t[0] for t in KETERAMPILAN_TYPE_CHOICES]

    rows = []
    for student in students:
        sp = pen_dict.get(student.id, {})
        p_scores = {t: sp.get(t, {}).get("score", 0) for t in pengetahuan_types}
        p_desk = {
            t: sp.get(t, {}).get("deskripsi", "belum di isi") for t in pengetahuan_types
        }
        sk = ket_dict.get(student.id, {})
        k_scores = {t: sk.get(t, {}).get("score", 0) for t in keterampilan_types}
        k_desk = {
            t: sk.get(t, {}).get("deskripsi", "belum di isi")
            for t in keterampilan_types
        }
        mid_score = mid_dict.get(student.id, 0)
        final_score = final_dict.get(student.id, 0)
        rata_pengetahuan = round(sum(p_scores.values()) / 5)
        rata_keterampilan = round(sum(k_scores.values()) / 3)
        nilai_raport = round((2 * rata_pengetahuan + mid_score + final_score) / 4)

        rows.append(
            {
                "tahun_ajaran": f"{tahun_ajaran.tahun_mulai}/{tahun_ajaran.tahun_selesai}",
                "semester": tahun_ajaran.semester,
                "mainkelas": student.mainkelas,
                "subkelas": student.subkelas,
                "nisn": student.nisn,
                "nama_lengkap": student.nama_lengkap,
                "gender": "Laki-laki" if student.gender == "L" else "Perempuan",
                "p1": p_scores.get("P1", 0),
                "p1_deskripsi": p_desk.get("P1", "belum di isi"),
                "p2": p_scores.get("P2", 0),
                "p2_deskripsi": p_desk.get("P2", "belum di isi"),
                "p3": p_scores.get("P3", 0),
                "p3_deskripsi": p_desk.get("P3", "belum di isi"),
                "p4": p_scores.get("P4", 0),
                "p4_deskripsi": p_desk.get("P4", "belum di isi"),
                "p5": p_scores.get("P5", 0),
                "p5_deskripsi": p_desk.get("P5", "belum di isi"),
                "k1": k_scores.get("K1", 0),
                "k1_deskripsi": k_desk.get("K1", "belum di isi"),
                "k2": k_scores.get("K2", 0),
                "k2_deskripsi": k_desk.get("K2", "belum di isi"),
                "k3": k_scores.get("K3", 0),
                "k3_deskripsi": k_desk.get("K3", "belum di isi"),
                "midtest": mid_score,
                "finaltest": final_score,
                "rata_pengetahuan": rata_pengetahuan,
                "rata_keterampilan": rata_keterampilan,
                "nilai_raport": nilai_raport,
            }
        )

    return rows


def export_raport_to_excel(rows, sheet_name="Raport"):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name[:31]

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

    for r in rows:
        ws.append(
            [
                r["tahun_ajaran"],
                r["semester"],
                r["mainkelas"],
                r["subkelas"],
                r["nisn"],
                r["nama_lengkap"],
                r["gender"],
                r["p1"],
                r["p1_deskripsi"],
                r["p2"],
                r["p2_deskripsi"],
                r["p3"],
                r["p3_deskripsi"],
                r["p4"],
                r["p4_deskripsi"],
                r["p5"],
                r["p5_deskripsi"],
                r["k1"],
                r["k1_deskripsi"],
                r["k2"],
                r["k2_deskripsi"],
                r["k3"],
                r["k3_deskripsi"],
                r["midtest"],
                r["finaltest"],
                r["rata_pengetahuan"],
                r["rata_keterampilan"],
                r["nilai_raport"],
            ]
        )

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f"attachment; filename={sheet_name}.xlsx"
    wb.save(response)
    return response
