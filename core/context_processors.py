from core.models.maindata import TahunAjaran


def tahun_aktif_context(request):
    tahun_aktif = TahunAjaran.objects.filter(is_active=True).first()
    return {"tahun_aktif": tahun_aktif}
