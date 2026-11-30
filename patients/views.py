from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PatientForm
from .models import Patient, Village


@login_required
@permission_required("patients.view_patient", raise_exception=True)
def patient_list(request):
    q = request.GET.get("q", "").strip()
    village = request.GET.get("village", "")
    patients = Patient.objects.select_related("village")
    if q:
        patients = patients.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    if village.isdigit():
        patients = patients.filter(village_id=village)

    page = Paginator(patients, 10).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "patients/list.html", {
        "page": page, "q": q, "village": village,
        "village_options": Village.objects.all(), "querystring": params.urlencode(),
    })


@login_required
@permission_required("patients.add_patient", raise_exception=True)
def patient_add(request):
    initial = {}
    if request.session.get("village_id"):
        initial["village"] = request.session["village_id"]
    form = PatientForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        patient = form.save(commit=False)
        patient.created_by = request.user
        patient.save()
        messages.success(request, f"{patient.name} registered. You can screen them now.")
        return redirect(patient)  # POST/redirect/GET
    return render(request, "patients/form.html", {"form": form, "title": "Register patient"})


@login_required
@permission_required("patients.change_patient", raise_exception=True)
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    form = PatientForm(request.POST or None, instance=patient)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Patient details updated.")
        return redirect(patient)
    return render(request, "patients/form.html", {"form": form, "title": f"Edit {patient.name}", "patient": patient})


@login_required
@permission_required("patients.view_patient", raise_exception=True)
def patient_detail(request, pk):
    patient = get_object_or_404(Patient.objects.select_related("village", "created_by"), pk=pk)
    screenings = patient.screenings.select_related("prediction", "screened_by")
    return render(request, "patients/detail.html", {"patient": patient, "screenings": screenings})
