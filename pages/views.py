from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import AccessRequestForm


def home(request):
    return render(request, "pages/home.html")


CONCEPTS = [
    ("Unit I", "Project and apps", "One project (netra) split into four apps: accounts, patients, screening and pages."),
    ("Unit II", "Views and URLs", "Function-based views, URL parameters such as /patients/<int:pk>/, namespaced URL names and custom 403/404/500 handlers."),
    ("Unit III", "Templates and tests", "Template inheritance from base.html, partial includes, for/if tags, and a Django TestCase suite in every app."),
    ("Unit IV", "Forms and CSRF", "ModelForms with field and cross-field validation, CSRF tokens on every POST, and POST/redirect/GET after each submit."),
    ("Unit V", "Models, ORM, admin", "Village, Patient, Screening, Prediction and Review linked by foreign keys, migrations, a customised admin, and Groups with permissions."),
    ("Unit VI", "Sessions and auth", "Function-based login/logout, a village remembered in the session, a text-size cookie, and permission-gated views."),
]


def how_it_works(request):
    return render(request, "pages/how_it_works.html", {"concepts": CONCEPTS})


def product(request):
    return render(request, "pages/product.html")


def evidence(request):
    return render(request, "pages/evidence.html")


def security(request):
    return render(request, "pages/security.html")


def about(request):
    return render(request, "pages/about.html")


def request_access(request):
    form = AccessRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect(reverse("pages:request_access") + "?sent=1")  # POST/redirect/GET
    return render(request, "pages/request_access.html", {"form": form, "sent": request.GET.get("sent") == "1"})


def error_403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def error_404(request, exception=None):
    return render(request, "errors/404.html", status=404)


def error_500(request):
    return render(request, "errors/500.html", status=500)


def csrf_failure(request, reason=""):
    return render(request, "errors/403.html", {"csrf": True}, status=403)
