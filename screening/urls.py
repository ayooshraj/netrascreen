from django.urls import path

from . import views

app_name = "screening"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("screening/new/<int:patient_pk>/", views.screening_new, name="new"),
    path("screening/<int:pk>/result/", views.screening_result, name="result"),
    path("review/queue/", views.review_queue, name="review_queue"),
    path("review/<int:pk>/", views.review_detail, name="review"),
]
