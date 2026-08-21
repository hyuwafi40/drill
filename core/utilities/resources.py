import openpyxl
from django.http import HttpResponse
from core.models.student import Student


def export_students_to_excel(students=None):
    if students is None:
        students = Student.objects.all().order_by(
            "mainkelas", "subkelas", "nama_lengkap"
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Students"

    headers = ["NISN", "Nama Lengkap", "Kelas Utama", "Sub Kelas", "Gender"]
    ws.append(headers)

    for s in students:
        gender_display = "Laki-laki" if s.gender == "L" else "Perempuan"
        ws.append([s.nisn, s.nama_lengkap, s.mainkelas, s.subkelas, gender_display])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = "attachment; filename=students.xlsx"
    wb.save(response)
    return response


def import_students_from_excel(file):
    wb = openpyxl.load_workbook(file)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=2, values_only=True))

    expected_header = ["NISN", "Nama Lengkap", "Kelas Utama", "Sub Kelas", "Gender"]
    actual_header = [cell.value for cell in ws[1]]
    if actual_header != expected_header:
        return None, f"Header tidak sesuai. Harus: {expected_header}"

    students_data = []
    errors = []

    for idx, row in enumerate(rows, start=2):
        if not any(row):
            continue

        nisn, nama_lengkap, mainkelas, subkelas, gender_str = row
        if not nisn or not nama_lengkap:
            errors.append(f"Baris {idx}: NISN dan Nama Lengkap wajib diisi.")
            continue

        gender = (
            "L" if (gender_str and str(gender_str).lower().startswith("l")) else "P"
        )
        student = Student(
            nisn=str(nisn).strip(),
            nama_lengkap=str(nama_lengkap).strip(),
            mainkelas=str(mainkelas).strip() if mainkelas else "",
            subkelas=str(subkelas).strip() if subkelas else "",
            gender=gender,
        )
        try:
            student.full_clean()
            students_data.append(student)
        except Exception as e:
            errors.append(f"Baris {idx}: {e}")

    if errors:
        return None, errors

    return students_data, None
