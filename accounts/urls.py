from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),
    path("village/", views.set_village, name="set_village"),
    path("text-size/", views.set_text_size, name="set_text_size"),
]
