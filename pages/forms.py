from django import forms

from netra.forms import BootstrapMixin

from .models import AccessRequest


class AccessRequestForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = AccessRequest
        fields = ["name", "email", "organisation", "role", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3})}

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if AccessRequest.objects.filter(email=email, status="new").exists():
            raise forms.ValidationError("A request for this email is already waiting for review.")
        return email
