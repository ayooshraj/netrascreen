from django import forms

from netra.forms import BootstrapMixin

from .models import Patient


class PatientForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["name", "age", "sex", "diabetes_years", "phone", "village", "consent_given"]
        labels = {"consent_given": "Patient has agreed to retinal screening"}
        help_texts = {"consent_given": ""}  # the label already says it

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        if len(name) < 2:
            raise forms.ValidationError("Please enter the patient's full name.")
        return name

    def clean_consent_given(self):
        if not self.cleaned_data["consent_given"]:
            raise forms.ValidationError("Consent is required before registering a patient.")
        return True

    def clean(self):
        data = super().clean()
        age, years = data.get("age"), data.get("diabetes_years")
        if age is not None and years is not None and years > age:
            self.add_error("diabetes_years", "Diabetes duration cannot be longer than the patient's age.")
        return data
