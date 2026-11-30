from .roles import role_of


def preferences(request):
    """Expose cookie/session preferences to every template (Unit VI)."""
    user = getattr(request, "user", None)
    ctx = {
        "text_size": request.COOKIES.get("text_size", "normal"),
        "session_village_id": request.session.get("village_id"),
    }
    if user is not None and user.is_authenticated:
        from patients.models import Village

        ctx["role_label"] = role_of(user)
        ctx["villages"] = Village.objects.all()  # lazy: only runs if rendered
    return ctx
