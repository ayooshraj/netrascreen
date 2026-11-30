from django.contrib import admin

from .models import AccessRequest


@admin.register(AccessRequest)
class AccessRequestAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "organisation", "role", "status", "created_at")
    list_filter = ("status", "role")
    list_editable = ("status",)
    search_fields = ("name", "email", "organisation")
