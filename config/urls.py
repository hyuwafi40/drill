from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.urls import include, path, re_path
from django.views import View
from django.views.static import serve


class LoginView(View):
    template_name = "index.html"

    def get(self, request):
        if request.user.is_authenticated:
            return redirect("core:index")
        return render(request, self.template_name)

    def post(self, request):
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(
                    request, f"Selamat datang, {user.get_full_name() or user.username}!"
                )
                return redirect("core:index")
            else:
                messages.error(request, "Akun Anda telah dinonaktifkan.")
                return render(request, self.template_name)
        messages.error(request, "Username atau Password salah!")
        return render(request, self.template_name)


def logout_view(request):
    logout(request)
    messages.info(request, "Anda telah keluar.")
    return redirect("blog:index")


urlpatterns = [
    path("", include(("blog.urls", "blog"), namespace="blog")),
    path("admin/", admin.site.urls),
    path("core/", include(("core.urls", "core"), namespace="core")),
    path("login/", LoginView.as_view(), name="login"),
    path("out/", logout_view, name="logout"),
]
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    urlpatterns += [
        re_path(r"^static/(?P<path>.*)$", serve, {"document_root": settings.STATIC_ROOT}),
        re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    ]
