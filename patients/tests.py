from django.urls import reverse

from netra.testutils import NetraTestCase

from .forms import PatientForm
from .models import Patient


def valid_data(village, **overrides):
    data = {"name": "Ramesh Yadav", "age": 49, "sex": "M", "diabetes_years": 7,
            "phone": "9876543210", "village": village.pk, "consent_given": "on"}
    data.update(overrides)
    return data


class PatientFormTests(NetraTestCase):
    def test_valid_form(self):
        self.assertTrue(PatientForm(valid_data(self.village)).is_valid())

    def test_consent_is_required(self):
        form = PatientForm(valid_data(self.village, consent_given=""))
        self.assertFalse(form.is_valid())
        self.assertIn("consent_given", form.errors)

    def test_bad_phone_rejected(self):
        self.assertIn("phone", PatientForm(valid_data(self.village, phone="12345")).errors)

    def test_diabetes_duration_cannot_exceed_age(self):
        form = PatientForm(valid_data(self.village, age=30, diabetes_years=40))
        self.assertIn("diabetes_years", form.errors)

    def test_name_whitespace_is_normalised(self):
        form = PatientForm(valid_data(self.village, name="  Ramesh   Yadav "))
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["name"], "Ramesh Yadav")


class PatientViewTests(NetraTestCase):
    def test_list_requires_login(self):
        self.assertEqual(self.client.get(reverse("patients:list")).status_code, 302)

    def test_worker_can_add_patient_and_is_redirected(self):
        self.login(self.worker)
        r = self.client.post(reverse("patients:add"), valid_data(self.village))
        patient = Patient.objects.get(name="Ramesh Yadav")
        self.assertRedirects(r, patient.get_absolute_url())
        self.assertEqual(patient.created_by, self.worker)

    def test_doctor_cannot_add_patient(self):
        self.login(self.doctor)
        self.assertEqual(self.client.get(reverse("patients:add")).status_code, 403)

    def test_search_filters_results(self):
        self.login(self.worker)
        self.assertContains(self.client.get(reverse("patients:list"), {"q": "Kamla"}), "Kamla Devi")
        self.assertNotContains(self.client.get(reverse("patients:list"), {"q": "zzz"}), "Kamla Devi")

    def test_detail_404_for_unknown_patient(self):
        self.login(self.worker)
        self.assertEqual(self.client.get(reverse("patients:detail", args=[9999])).status_code, 404)

    def test_session_village_prefills_registration(self):
        self.login(self.worker)
        self.client.post(reverse("accounts:set_village"), {"village": self.village.pk})
        r = self.client.get(reverse("patients:add"))
        self.assertEqual(r.context["form"].initial["village"], self.village.pk)
