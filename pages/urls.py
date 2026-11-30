from django.urls import path

from . import views

app_name = "pages"

urlpatterns = [
    path("", views.home, name="home"),
    path("how-it-works/", views.how_it_works, name="how_it_works"),
    path("product/", views.product, name="product"),
    path("evidence/", views.evidence, name="evidence"),
    path("trust/", views.security, name="security"),
    path("about/", views.about, name="about"),
    path("request-access/", views.request_access, name="request_access"),
]
