import json
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count
from django.views.generic import TemplateView
from core.models import Student, MataPelajaran, TahunAjaran, Raport
from core.models.assessment import Pengetahuan, Keterampilan, Midtest, Finaltest


class IndexView(LoginRequiredMixin, TemplateView):
    template_name = "core/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        context["tahun_aktif"] = tahun_aktif

        total_students = Student.objects.count()
        total_mapel = MataPelajaran.objects.count()
        context["total_students"] = total_students
        context["total_mapel"] = total_mapel

        if tahun_aktif:
            combinations = total_students * total_mapel
            pen_filled = Pengetahuan.objects.filter(
                tahun_ajaran=tahun_aktif, score__gt=0
            ).count()
            pen_possible = combinations * 5
            context["progress"] = {
                "pengetahuan": {
                    "percent": (
                        round((pen_filled / pen_possible) * 100) if pen_possible else 0
                    ),
                    "filled": pen_filled,
                    "total": pen_possible,
                },
                "keterampilan": {
                    "filled": Keterampilan.objects.filter(
                        tahun_ajaran=tahun_aktif, score__gt=0
                    ).count(),
                    "total": combinations * 3,
                },
                "midtest": {
                    "filled": Midtest.objects.filter(
                        tahun_ajaran=tahun_aktif, score__gt=0
                    ).count(),
                    "total": combinations,
                },
                "finaltest": {
                    "filled": Finaltest.objects.filter(
                        tahun_ajaran=tahun_aktif, score__gt=0
                    ).count(),
                    "total": combinations,
                },
            }
            for key in ["keterampilan", "midtest", "finaltest"]:
                total = context["progress"][key]["total"]
                filled = context["progress"][key]["filled"]
                context["progress"][key]["percent"] = (
                    round((filled / total) * 100) if total else 0
                )
            rata = Raport.objects.filter(tahun_ajaran=tahun_aktif).aggregate(
                p=Avg("pengetahuan_score"),
                k=Avg("keterampilan_score"),
                mid=Avg("midtest_score"),
                fin=Avg("finaltest_score"),
            )
            radar_data = {
                "labels": ["Pengetahuan", "Keterampilan", "Midtest", "Finaltest"],
                "values": [
                    round(rata["p"] or 0, 1),
                    round(rata["k"] or 0, 1),
                    round(rata["mid"] or 0, 1),
                    round(rata["fin"] or 0, 1),
                ],
            }
            context["radar_json"] = json.dumps(radar_data)
            context["has_radar"] = any(v > 0 for v in radar_data["values"])
            kelas_list = (
                Student.objects.values_list("mainkelas", flat=True)
                .distinct()
                .order_by("mainkelas")
            )
            stacked_data = []
            for mk in kelas_list:
                students_in_class = Student.objects.filter(mainkelas=mk)
                total_stu = students_in_class.count()
                mapel_count = MataPelajaran.objects.count()
                possible_pen = total_stu * mapel_count * 5
                filled_pen = Pengetahuan.objects.filter(
                    student__mainkelas=mk, tahun_ajaran=tahun_aktif, score__gt=0
                ).count()
                possible_ket = total_stu * mapel_count * 3
                filled_ket = Keterampilan.objects.filter(
                    student__mainkelas=mk, tahun_ajaran=tahun_aktif, score__gt=0
                ).count()
                possible_mid = total_stu * mapel_count
                filled_mid = Midtest.objects.filter(
                    student__mainkelas=mk, tahun_ajaran=tahun_aktif, score__gt=0
                ).count()
                possible_fin = total_stu * mapel_count
                filled_fin = Finaltest.objects.filter(
                    student__mainkelas=mk, tahun_ajaran=tahun_aktif, score__gt=0
                ).count()
                stacked_data.append(
                    {
                        "kelas": mk,
                        "pengetahuan": (
                            round((filled_pen / possible_pen) * 100, 1)
                            if possible_pen
                            else 0
                        ),
                        "keterampilan": (
                            round((filled_ket / possible_ket) * 100, 1)
                            if possible_ket
                            else 0
                        ),
                        "midtest": (
                            round((filled_mid / possible_mid) * 100, 1)
                            if possible_mid
                            else 0
                        ),
                        "finaltest": (
                            round((filled_fin / possible_fin) * 100, 1)
                            if possible_fin
                            else 0
                        ),
                    }
                )
            context["stacked_json"] = json.dumps(stacked_data)
            context["has_stacked"] = len(stacked_data) > 0 and any(
                item["pengetahuan"] > 0
                or item["keterampilan"] > 0
                or item["midtest"] > 0
                or item["finaltest"] > 0
                for item in stacked_data
            )
            raports = Raport.objects.filter(tahun_ajaran=tahun_aktif)
            kurang = raports.filter(score__lt=50).count()
            cukup = raports.filter(score__gte=50, score__lt=70).count()
            baik = raports.filter(score__gte=70, score__lt=85).count()
            sangat_baik = raports.filter(score__gte=85).count()
            doughnut_data = [
                {"kategori": "Kurang", "jumlah": kurang},
                {"kategori": "Cukup", "jumlah": cukup},
                {"kategori": "Baik", "jumlah": baik},
                {"kategori": "Sangat Baik", "jumlah": sangat_baik},
            ]
            context["doughnut_json"] = json.dumps(doughnut_data)
            context["has_doughnut"] = any(item["jumlah"] > 0 for item in doughnut_data)
            top_raports = (
                Raport.objects.filter(tahun_ajaran=tahun_aktif)
                .select_related("student", "mapel")
                .order_by("-score")[:5]
            )
            context["top_students"] = top_raports
        else:
            context["progress"] = None
            context["radar_json"] = json.dumps({})
            context["has_radar"] = False
            context["stacked_json"] = json.dumps([])
            context["has_stacked"] = False
            context["doughnut_json"] = json.dumps([])
            context["has_doughnut"] = False
            context["top_students"] = []

        return context
