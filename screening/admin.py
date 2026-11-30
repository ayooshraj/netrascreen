from django.contrib import admin

from .models import Prediction, Review, Screening


@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = ("patient", "eye", "screened_by", "captured_at")
    list_filter = ("eye",)
    search_fields = ("patient__name",)


@admin.register(Prediction)
class PredictionAdmin(admin.ModelAdmin):
    list_display = ("screening", "grade", "confidence", "model_version", "created_at")
    list_filter = ("grade", "model_version")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("prediction", "doctor", "agrees", "final_grade", "reviewed_at")
    list_filter = ("agrees",)
