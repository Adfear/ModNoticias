"""Vistas de registro, inicio de sesión y espacio personal."""

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from noticias.forms import AccesoForm, RegistroForm, UserEmailForm
from noticias.models import Game, UserLibrary


@login_required
def mi_espacio(request):
    email_form = UserEmailForm(request.POST or None, instance=request.user)
    if request.method == "POST" and email_form.is_valid():
        email_form.save()
        return redirect(f"{reverse('noticias:mi_espacio')}?email_saved=1")
    return render(request, "noticias/colecciones.html", {
        "seccion": "colecciones",
        "titulo": _("Mi espacio"),
        "juegos": Game.objects.all(),
        "cuenta": True,
        "email_form": email_form,
    })


def registro(request):
    if request.user.is_authenticated:
        return redirect("noticias:mi_espacio")
    form = RegistroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        UserLibrary.objects.create(user=user)
        login(request, user)
        return redirect("noticias:mi_espacio")
    return render(request, "noticias/cuenta_registro.html", {
        "seccion": "cuenta",
        "titulo": _("Crear cuenta"),
        "form": form,
    })


def acceso(request):
    if request.user.is_authenticated:
        return redirect("noticias:mi_espacio")
    form = AccesoForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        destino = request.POST.get("next") or request.GET.get("next")
        if destino and url_has_allowed_host_and_scheme(
            destino,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(destino)
        return redirect("noticias:mi_espacio")
    return render(request, "noticias/cuenta_acceso.html", {
        "seccion": "cuenta",
        "titulo": _("Entrar"),
        "form": form,
        "next": request.POST.get("next") or request.GET.get("next", ""),
    })


@require_POST
def salir(request):
    logout(request)
    return redirect("noticias:inicio")
