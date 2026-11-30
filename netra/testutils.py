"""Shared helpers for the test suites."""
import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from accounts.roles import DOCTOR, HEALTH_WORKER, ensure_roles
from patients.models import Patient, Village

_TMP_MEDIA = tempfile.mkdtemp(prefix="netra-test-media-")


def sample_image(name="eye.jpg", size=(320, 320), fmt="JPEG", color=(180, 70, 40)):
    buf = BytesIO()
    Image.new("RGB", size, color).save(buf, format=fmt)
    content_type = "image/jpeg" if fmt == "JPEG" else "image/png"
    return SimpleUploadedFile(name, buf.getvalue(), content_type=content_type)


@override_settings(MEDIA_ROOT=_TMP_MEDIA, DR_BACKEND="demo")
class NetraTestCase(TestCase):
    """Creates roles, a health worker, a doctor, a village and a patient."""

    password = "pass-12345-test"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(_TMP_MEDIA, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        ensure_roles()
        cls.worker = User.objects.create_user("worker", password=cls.password, first_name="Meena")
        cls.worker.groups.add(Group.objects.get(name=HEALTH_WORKER))
        cls.doctor = User.objects.create_user("doctor", password=cls.password, first_name="Rao")
        cls.doctor.groups.add(Group.objects.get(name=DOCTOR))
        cls.village = Village.objects.create(name="Rampur", district="Sitapur", state="UP")
        cls.patient = Patient.objects.create(
            name="Kamla Devi", age=58, sex="F", diabetes_years=12,
            village=cls.village, created_by=cls.worker, consent_given=True,
        )

    def login(self, user):
        self.client.force_login(user)
