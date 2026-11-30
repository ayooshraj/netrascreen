"""Role definitions: Django Groups carrying model permissions (Units V and VI)."""
from django.contrib.auth.models import Group, Permission

HEALTH_WORKER = "HealthWorker"
DOCTOR = "Doctor"

ROLE_PERMISSIONS = {
    HEALTH_WORKER: [
        "add_patient", "change_patient", "view_patient",
        "add_screening", "view_screening", "view_prediction",
    ],
    DOCTOR: [
        "view_patient", "view_screening", "view_prediction",
        "add_review", "change_review", "view_review",
    ],
}


def ensure_roles():
    """Create the groups and attach their permissions (safe to call repeatedly)."""
    for name, codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=name)
        perms = Permission.objects.filter(
            codename__in=codenames,
            content_type__app_label__in=["patients", "screening"],
        )
        group.permissions.set(perms)


def role_of(user):
    if not user.is_authenticated:
        return ""
    if user.is_superuser:
        return "Admin"
    names = set(user.groups.values_list("name", flat=True))
    if DOCTOR in names:
        return "Doctor"
    if HEALTH_WORKER in names:
        return "Health worker"
    return "Staff"
