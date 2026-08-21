from django.shortcuts import render
from django.views import View
from core.models.assessment import Keterampilan
from core.models.maindata import MataPelajaran, TahunAjaran
from core.models.student import Student
from core.utilities.constants import KETERAMPILAN_TYPE_CHOICES


class KeterampilanListView(View):
    template_name = "blog/keterampilan.html"

    def get(self, request):
        tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
        if not tahun_aktif:
            return render(
                request,
                self.template_name,
                {"is_empty": True, "message": "Tidak ada tahun ajaran aktif."},
            )
        mapel_list = MataPelajaran.objects.all().order_by("kode")
        if not mapel_list.exists():
            return render(
                request,
                self.template_name,
                {"is_empty": True, "message": "Belum ada data mata pelajaran."},
            )
        mapel_id = request.GET.get("mapel")
        mainkelas = request.GET.get("mainkelas", "").strip()
        subkelas = request.GET.get("subkelas", "").strip()
        try:
            selected_mapel = (
                MataPelajaran.objects.get(pk=mapel_id)
                if mapel_id
                else mapel_list.first()
            )
        except MataPelajaran.DoesNotExist:
            selected_mapel = mapel_list.first()
        mainkelas_list = (
            Student.objects.values_list("mainkelas", flat=True)
            .distinct()
            .order_by("mainkelas")
        )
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

        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )
        if mainkelas:
            students = students.filter(mainkelas=mainkelas)
        if subkelas:
            students = students.filter(subkelas=subkelas)

        keterampilan_qs = Keterampilan.objects.filter(
            mapel=selected_mapel, tahun_ajaran=tahun_aktif
        )
        ket_dict = {}
        deskripsi_global = {}
        types = [t[0] for t in KETERAMPILAN_TYPE_CHOICES]

        for k in keterampilan_qs:
            ket_dict.setdefault(k.student_id, {})[k.type] = k.score

        for t in types:
            sample = keterampilan_qs.filter(type=t).first()
            deskripsi_global[t] = (
                sample.deskripsi if sample and sample.deskripsi else "belum di isi"
            )

        types_with_desc = [{"type": t, "deskripsi": deskripsi_global[t]} for t in types]
        rows = []
        for s in students:
            s_scores = ket_dict.get(s.id, {})
            scores_list = [s_scores.get(t, "-") for t in types]
            rows.append(
                {
                    "id": s.id,
                    "nisn": s.nisn,
                    "nama": s.nama_lengkap,
                    "kelas": f"{s.mainkelas}/{s.subkelas}",
                    "scores": scores_list,
                }
            )
        context = {
            "is_empty": False,
            "tahun_aktif": tahun_aktif,
            "mapel_list": mapel_list,
            "selected_mapel": selected_mapel,
            "mainkelas_list": mainkelas_list,
            "subkelas_list": subkelas_list,
            "selected_mainkelas": mainkelas,
            "selected_subkelas": subkelas,
            "rows": rows,
            "types": types,
            "types_with_desc": types_with_desc,
        }
        return render(request, self.template_name, context)
