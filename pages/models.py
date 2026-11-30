from django.db import models


class AccessRequest(models.Model):
    """A visitor asking for a staff account. An administrator decides; nothing is automatic."""

    ROLE_CHOICES = [("worker", "Health worker"), ("doctor", "Eye doctor"), ("manager", "Programme manager")]
    STATUS_CHOICES = [("new", "New"), ("approved", "Approved"), ("declined", "Declined")]

    name = models.CharField("Full name", max_length=120)
    email = models.EmailField("Work email")
    organisation = models.CharField("Health centre or organisation", max_length=160)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    message = models.TextField("Anything we should know?", blank=True, max_length=600)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_role_display()})"
