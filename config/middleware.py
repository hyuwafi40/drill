from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.urls import reverse


class StaffRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith("/core/") and not request.path.startswith("/core/login/"):
            if not request.user.is_authenticated:
                messages.error(request, "Silakan login terlebih dahulu.")
                return redirect(reverse("login"))
            if not (request.user.is_staff or request.user.is_superuser):
                messages.error(request, "Anda tidak memiliki izin mengakses area ini.")
                logout(request)
                return redirect(reverse("blog:index"))

        return self.get_response(request)
