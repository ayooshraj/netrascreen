from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import Group, User

from netra.forms import BootstrapMixin

from .roles import DOCTOR, HEALTH_WORKER, ensure_roles


class LoginForm(BootstrapMixin, AuthenticationForm):
    pass


class RegisterForm(BootstrapMixin, UserCreationForm):
    ROLE_CHOICES = [(HEALTH_WORKER, "Health worker"), (DOCTOR, "Doctor")]

    first_name = forms.CharField(max_length=60)
    last_name = forms.CharField(max_length=60, required=False)
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            ensure_roles()
            user.groups.add(Group.objects.get(name=self.cleaned_data["role"]))
        return user
