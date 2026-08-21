from django.db.models import Avg
from django.db.models.signals import post_save, post_delete
from core.models.assessment import Pengetahuan, Keterampilan, Midtest, Finaltest, Raport
from core.models.student import Student
from core.models.maindata import MataPelajaran, TahunAjaran


def update_or_create_raport(student, mapel, tahun_ajaran):
    pengetahuan_avg = (
        Pengetahuan.objects.filter(
            student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
        ).aggregate(avg=Avg("score"))["avg"]
        or 0
    )

    keterampilan_avg = (
        Keterampilan.objects.filter(
            student=student, mapel=mapel, tahun_ajaran=tahun_ajaran
        ).aggregate(avg=Avg("score"))["avg"]
        or 0
    )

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

    pengetahuan_avg = round(pengetahuan_avg)
    keterampilan_avg = round(keterampilan_avg)

    total_score = round((2 * pengetahuan_avg + mid_score + final_score) / 4)

    raport, _ = Raport.objects.get_or_create(
        student=student,
        mapel=mapel,
        tahun_ajaran=tahun_ajaran,
        defaults={
            "pengetahuan_score": pengetahuan_avg,
            "keterampilan_score": keterampilan_avg,
            "midtest_score": mid_score,
            "finaltest_score": final_score,
            "score": total_score,
        },
    )
    if not _:
        raport.pengetahuan_score = pengetahuan_avg
        raport.keterampilan_score = keterampilan_avg
        raport.midtest_score = mid_score
        raport.finaltest_score = final_score
        raport.score = total_score
        raport.save()


def _fk_valid(instance):
    return (
        Student.objects.filter(pk=instance.student_id).exists()
        and MataPelajaran.objects.filter(pk=instance.mapel_id).exists()
        and TahunAjaran.objects.filter(pk=instance.tahun_ajaran_id).exists()
    )


def handle_assessment_change(sender, instance, **kwargs):
    if _fk_valid(instance):
        update_or_create_raport(instance.student, instance.mapel, instance.tahun_ajaran)


for model in (Pengetahuan, Keterampilan, Midtest, Finaltest):
    post_save.connect(handle_assessment_change, sender=model)
    post_delete.connect(handle_assessment_change, sender=model)
