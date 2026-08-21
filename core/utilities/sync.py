from django.db import transaction
from core.models.assessment import Pengetahuan, Keterampilan, Midtest, Finaltest
from core.models.maindata import MataPelajaran, TahunAjaran
from core.models.student import Student
from core.utilities.constants import PENGETAHUAN_TYPE_CHOICES, KETERAMPILAN_TYPE_CHOICES
from core.utilities.signals import update_or_create_raport


def bulk_create_assessments(tahun_ajaran):
    if not isinstance(tahun_ajaran, TahunAjaran):
        raise ValueError("tahun_ajaran must be a TahunAjaran instance")

    students = Student.objects.all()
    mapels = MataPelajaran.objects.all()
    created_count = 0

    pengetahuan_types = [t[0] for t in PENGETAHUAN_TYPE_CHOICES]
    keterampilan_types = [t[0] for t in KETERAMPILAN_TYPE_CHOICES]

    with transaction.atomic():
        existing_pengetahuans = Pengetahuan.objects.filter(
            tahun_ajaran=tahun_ajaran
        ).values_list("student_id", "mapel_id", "type")
        existing_set = set(existing_pengetahuans)

        new_pengetahuans = []
        for student in students:
            for mapel in mapels:
                for t in pengetahuan_types:
                    key = (student.pk, mapel.pk, t)
                    if key not in existing_set:
                        new_pengetahuans.append(
                            Pengetahuan(
                                student=student,
                                mapel=mapel,
                                tahun_ajaran=tahun_ajaran,
                                type=t,
                                score=0,
                                deskripsi="belum di isi",
                            )
                        )
        if new_pengetahuans:
            created = Pengetahuan.objects.bulk_create(
                new_pengetahuans, ignore_conflicts=True
            )
            created_count += len(created)
            for pengetahuan in created:
                update_or_create_raport(
                    pengetahuan.student, pengetahuan.mapel, tahun_ajaran
                )

        existing_keterampilans = Keterampilan.objects.filter(
            tahun_ajaran=tahun_ajaran
        ).values_list("student_id", "mapel_id", "type")
        existing_set = set(existing_keterampilans)

        new_keterampilans = []
        for student in students:
            for mapel in mapels:
                for t in keterampilan_types:
                    key = (student.pk, mapel.pk, t)
                    if key not in existing_set:
                        new_keterampilans.append(
                            Keterampilan(
                                student=student,
                                mapel=mapel,
                                tahun_ajaran=tahun_ajaran,
                                type=t,
                                score=0,
                                deskripsi="belum di isi",
                            )
                        )
        if new_keterampilans:
            created = Keterampilan.objects.bulk_create(
                new_keterampilans, ignore_conflicts=True
            )
            created_count += len(created)
            for keterampilan in created:
                update_or_create_raport(
                    keterampilan.student, keterampilan.mapel, tahun_ajaran
                )

        existing_midtests = Midtest.objects.filter(
            tahun_ajaran=tahun_ajaran
        ).values_list("student_id", "mapel_id")
        existing_set = set(existing_midtests)

        new_midtests = []
        for student in students:
            for mapel in mapels:
                key = (student.pk, mapel.pk)
                if key not in existing_set:
                    new_midtests.append(
                        Midtest(
                            student=student,
                            mapel=mapel,
                            tahun_ajaran=tahun_ajaran,
                            score=0,
                        )
                    )
        if new_midtests:
            created = Midtest.objects.bulk_create(new_midtests, ignore_conflicts=True)
            created_count += len(created)
            for midtest in created:
                update_or_create_raport(midtest.student, midtest.mapel, tahun_ajaran)

        existing_finaltests = Finaltest.objects.filter(
            tahun_ajaran=tahun_ajaran
        ).values_list("student_id", "mapel_id")
        existing_set = set(existing_finaltests)

        new_finaltests = []
        for student in students:
            for mapel in mapels:
                key = (student.pk, mapel.pk)
                if key not in existing_set:
                    new_finaltests.append(
                        Finaltest(
                            student=student,
                            mapel=mapel,
                            tahun_ajaran=tahun_ajaran,
                            score=0,
                        )
                    )
        if new_finaltests:
            created = Finaltest.objects.bulk_create(
                new_finaltests, ignore_conflicts=True
            )
            created_count += len(created)
            for finaltest in created:
                update_or_create_raport(
                    finaltest.student, finaltest.mapel, tahun_ajaran
                )

    return created_count
