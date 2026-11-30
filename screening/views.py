from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from patients.models import Patient

from .forms import ReviewForm, ScreeningUploadForm
from .models import GRADE_CHOICES, Prediction, Review, Screening
from .services import run_screening


@login_required
def dashboard(request):
    counts = dict(Prediction.objects.values_list("grade").annotate(c=Count("id")))
    total = sum(counts.values()) or 1
    distribution = [
        {"grade": g, "label": label, "count": counts.get(g, 0), "pct": round(counts.get(g, 0) * 100 / total)}
        for g, label in GRADE_CHOICES
    ]
    context = {
        "patient_count": Patient.objects.count(),
        "screening_count": Screening.objects.count(),
        "referable_count": Prediction.objects.filter(grade__gte=2).count(),
        "pending_review": Prediction.objects.filter(grade__gte=2, review__isnull=True).count(),
        "recent": Prediction.objects.select_related("screening__patient__village").order_by("-created_at")[:6],
        "distribution": distribution,
    }
    return render(request, "screening/dashboard.html", context)


@login_required
@permission_required("screening.add_screening", raise_exception=True)
def screening_new(request, patient_pk):
    patient = get_object_or_404(Patient, pk=patient_pk)
    form = ScreeningUploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        screening = form.save(commit=False)
        screening.patient = patient
        screening.screened_by = request.user
        screening.save()
        run_screening(screening)
        messages.success(request, "Screening complete.")
        return redirect(screening)
    return render(request, "screening/upload.html", {"form": form, "patient": patient})


@login_required
@permission_required("screening.view_prediction", raise_exception=True)
def screening_result(request, pk):
    screening = get_object_or_404(
        Screening.objects.select_related("patient__village", "screened_by", "prediction"), pk=pk
    )
    prediction = screening.prediction
    review = getattr(prediction, "review", None)
    return render(request, "screening/result.html", {
        "screening": screening, "prediction": prediction, "review": review,
    })


@login_required
@permission_required("screening.add_review", raise_exception=True)
def review_queue(request):
    pending = (
        Prediction.objects.filter(grade__gte=2, review__isnull=True)
        .select_related("screening__patient__village")
        .order_by("-grade", "created_at")
    )
    done = (
        Review.objects.select_related("prediction__screening__patient", "doctor")
        .order_by("-reviewed_at")[:5]
    )
    return render(request, "screening/review_queue.html", {"pending": pending, "done": done})


@login_required
@permission_required("screening.add_review", raise_exception=True)
def review_detail(request, pk):
    prediction = get_object_or_404(
        Prediction.objects.select_related("screening__patient__village"), pk=pk
    )
    if hasattr(prediction, "review"):
        messages.info(request, "This case has already been reviewed.")
        return redirect(prediction.screening)
    form = ReviewForm(request.POST or None, prediction=prediction, initial={"agrees": True})
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.prediction = prediction
        review.doctor = request.user
        review.save()
        messages.success(request, "Review saved.")
        return redirect("screening:review_queue")
    return render(request, "screening/review_form.html", {"form": form, "prediction": prediction})
