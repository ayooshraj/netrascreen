from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from patients.models import Village

from .forms import LoginForm, RegisterForm


def _safe_next(request, fallback):
    target = request.POST.get("next") or request.GET.get("next") or ""
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return target
    return fallback


def login_view(request):
    if request.user.is_authenticated:
        return redirect("screening:dashboard")
    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        messages.success(request, f"Welcome back, {form.get_user().first_name or form.get_user().username}.")
        return redirect(_safe_next(request, "screening:dashboard"))
    return render(request, "accounts/login.html", {"form": form, "next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect("pages:home")


@login_required
@permission_required("auth.add_user", raise_exception=True)
def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        messages.success(request, f"Account created for {user.username}.")
        return redirect("accounts:register")
    return render(request, "accounts/register.html", {"form": form})


@login_required
@require_POST
def set_village(request):
    """Remember the working village/camp in the session."""
    village = Village.objects.filter(pk=request.POST.get("village") or None).first()
    if village:
        request.session["village_id"] = village.pk
        request.session["village_name"] = village.name
        messages.success(request, f"Working in {village.name}.")
    else:
        request.session.pop("village_id", None)
        request.session.pop("village_name", None)
    return redirect(_safe_next(request, "screening:dashboard"))


@require_POST
def set_text_size(request):
    """Remember the large-text preference in a cookie."""
    size = "large" if request.POST.get("size") == "large" else "normal"
    response = redirect(_safe_next(request, "pages:home"))
    response.set_cookie("text_size", size, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return response
