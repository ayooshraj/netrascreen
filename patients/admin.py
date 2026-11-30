from django.contrib import admin

from .models import Patient, Village


@admin.register(Village)
class VillageAdmin(admin.ModelAdmin):
    list_display = ("name", "district", "state")
    search_fields = ("name", "district")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("name", "age", "sex", "village", "diabetes_years", "consent_given", "created_by", "created_at")
    list_filter = ("village", "sex", "consent_given")
    search_fields = ("name", "phone")
    date_hierarchy = "created_at"
