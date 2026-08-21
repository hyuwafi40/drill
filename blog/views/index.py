from django.views.generic import TemplateView
from blog.models import Hero


class IndexView(TemplateView):
    template_name = "blog/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["hero_slides"] = Hero.objects.all().order_by("urutan")
        return context
