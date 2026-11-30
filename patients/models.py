from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse


class Village(models.Model):
    name = models.CharField(max_length=80)
    district = models.CharField(max_length=80)
    state = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["name"]
        unique_together = [("name", "district")]

    def __str__(self):
        return f"{self.name}, {self.district}"


class Patient(models.Model):
    SEX_CHOICES = [("F", "Female"), ("M", "Male"), ("O", "Other")]

    name = models.CharField(max_length=120)
    age = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    sex = models.CharField(max_length=1, choices=SEX_CHOICES)
    diabetes_years = models.PositiveSmallIntegerField(
        default=0, validators=[MaxValueValidator(80)], help_text="Years since diabetes was diagnosed"
    )
    phone = models.CharField(
        max_length=10,
        blank=True,
        validators=[RegexValidator(r"^[6-9]\d{9}$", "Enter a valid 10-digit mobile number.")],
    )
    village = models.ForeignKey(Village, on_delete=models.PROTECT, related_name="patients")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="patients_registered"
    )
    consent_given = models.BooleanField(default=False, help_text="Patient agreed to retinal screening")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("patients:detail", args=[self.pk])

    @property
    def latest_prediction(self):
        from screening.models import Prediction

        return (
            Prediction.objects.filter(screening__patient=self)
            .select_related("screening")
            .order_by("-created_at")
            .first()
        )
