from django.conf import settings
from django.db import models
from django.urls import reverse

GRADE_CHOICES = [
    (0, "No DR"),
    (1, "Mild"),
    (2, "Moderate"),
    (3, "Severe"),
    (4, "Proliferative"),
]

# Plain-language guidance per grade. Grades 2+ are "referable".
RISK = {
    0: ("green", "success", "Low risk", "No signs of retinopathy found. Re-screen in 12 months and keep blood sugar controlled."),
    1: ("amber", "warning", "Watch closely", "Early changes seen. Re-screen in 6 months and review diabetes control."),
    2: ("red", "danger", "Refer", "Moderate changes. Refer to an eye hospital for a specialist exam."),
    3: ("red", "danger", "Refer soon", "Severe changes. Refer to an eye specialist urgently."),
    4: ("red", "danger", "Refer urgently", "Advanced disease. Send to an eye hospital immediately."),
}


class Screening(models.Model):
    EYE_CHOICES = [("L", "Left eye"), ("R", "Right eye")]

    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="screenings")
    screened_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="screenings_done"
    )
    eye = models.CharField(max_length=1, choices=EYE_CHOICES)
    image = models.ImageField(upload_to="fundus/%Y/%m/")
    captured_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-captured_at"]

    def __str__(self):
        return f"{self.patient} - {self.get_eye_display()}"

    def get_absolute_url(self):
        return reverse("screening:result", args=[self.pk])


class Prediction(models.Model):
    screening = models.OneToOneField(Screening, on_delete=models.CASCADE, related_name="prediction")
    grade = models.PositiveSmallIntegerField(choices=GRADE_CHOICES)
    confidence = models.FloatField(help_text="0 to 1")
    heatmap = models.ImageField(upload_to="heatmaps/%Y/%m/", blank=True)
    model_version = models.CharField(max_length=80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.screening} -> {self.get_grade_display()}"

    @property
    def referable(self):
        return self.grade >= 2

    @property
    def is_demo(self):
        return self.model_version.startswith("demo")

    @property
    def confidence_pct(self):
        return round(self.confidence * 100)

    @property
    def risk(self):
        level, tone, title, advice = RISK[self.grade]
        return {"level": level, "tone": tone, "title": title, "advice": advice}


class Review(models.Model):
    prediction = models.OneToOneField(Prediction, on_delete=models.CASCADE, related_name="review")
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="reviews")
    agrees = models.BooleanField(default=True)
    final_grade = models.PositiveSmallIntegerField(choices=GRADE_CHOICES)
    notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reviewed_at"]

    def __str__(self):
        return f"Review of {self.prediction}"
