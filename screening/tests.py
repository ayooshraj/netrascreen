from django.urls import reverse

from netra.testutils import NetraTestCase, sample_image

from .ml.predictor import predict
from .models import Prediction, Review, Screening
from .services import run_screening


def make_screening(testcase, color=(180, 70, 40)):
    s = Screening.objects.create(
        patient=testcase.patient, screened_by=testcase.worker, eye="L", image=sample_image(color=color)
    )
    return s, run_screening(s)


class PredictorTests(NetraTestCase):
    def test_demo_backend_is_deterministic_and_in_range(self):
        s, _ = make_screening(self)
        a, b = predict(s.image.path), predict(s.image.path)
        self.assertEqual((a.grade, a.confidence), (b.grade, b.confidence))
        self.assertIn(a.grade, range(5))
        self.assertTrue(0 <= a.confidence <= 1)
        self.assertTrue(a.model_version.startswith("demo"))

    def test_service_stores_prediction_and_heatmap(self):
        _, pred = make_screening(self)
        self.assertTrue(pred.heatmap.name.endswith(".jpg"))
        self.assertTrue(pred.is_demo)


class ModelLogicTests(NetraTestCase):
    def test_referable_only_from_grade_two(self):
        s, pred = make_screening(self)
        for grade, expected in [(0, False), (1, False), (2, True), (4, True)]:
            pred.grade = grade
            self.assertEqual(pred.referable, expected)

    def test_risk_levels(self):
        _, pred = make_screening(self)
        levels = {}
        for g in range(5):
            pred.grade = g
            levels[g] = pred.risk["level"]
        self.assertEqual(levels, {0: "green", 1: "amber", 2: "red", 3: "red", 4: "red"})


class UploadViewTests(NetraTestCase):
    def test_worker_upload_creates_prediction_and_redirects(self):
        self.login(self.worker)
        r = self.client.post(reverse("screening:new", args=[self.patient.pk]), {"eye": "R", "image": sample_image()})
        screening = Screening.objects.get()
        self.assertRedirects(r, screening.get_absolute_url())
        self.assertTrue(Prediction.objects.filter(screening=screening).exists())

    def test_non_image_is_rejected(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        self.login(self.worker)
        bad = SimpleUploadedFile("x.jpg", b"not an image", content_type="image/jpeg")
        r = self.client.post(reverse("screening:new", args=[self.patient.pk]), {"eye": "L", "image": bad})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Screening.objects.exists())

    def test_tiny_image_is_rejected(self):
        self.login(self.worker)
        r = self.client.post(
            reverse("screening:new", args=[self.patient.pk]),
            {"eye": "L", "image": sample_image(size=(50, 50))},
        )
        self.assertContains(r, "too small")

    def test_doctor_cannot_upload(self):
        self.login(self.doctor)
        self.assertEqual(self.client.get(reverse("screening:new", args=[self.patient.pk])).status_code, 403)

    def test_result_page_renders(self):
        self.login(self.worker)
        s, _ = make_screening(self)
        r = self.client.get(reverse("screening:result", args=[s.pk]))
        self.assertContains(r, "What influenced the grade")
        self.assertContains(r, "Demo mode")


class ReviewTests(NetraTestCase):
    def setUp(self):
        _, self.pred = make_screening(self)
        self.pred.grade = 3
        self.pred.save()
        self.url = reverse("screening:review", args=[self.pred.pk])

    def test_worker_cannot_review(self):
        self.login(self.worker)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_doctor_agrees(self):
        self.login(self.doctor)
        r = self.client.post(self.url, {"agrees": "on", "final_grade": "", "notes": "ok"})
        self.assertRedirects(r, reverse("screening:review_queue"))
        review = Review.objects.get()
        self.assertTrue(review.agrees)
        self.assertEqual(review.final_grade, 3)
        self.assertEqual(review.doctor, self.doctor)

    def test_disagreement_requires_different_grade(self):
        self.login(self.doctor)
        self.assertContains(self.client.post(self.url, {"final_grade": ""}), "Choose your grade")
        self.assertContains(self.client.post(self.url, {"final_grade": "3"}), "matches the AI grade")
        self.assertFalse(Review.objects.exists())

    def test_doctor_overrides_grade(self):
        self.login(self.doctor)
        self.client.post(self.url, {"final_grade": "1", "notes": "mild only"})
        review = Review.objects.get()
        self.assertFalse(review.agrees)
        self.assertEqual(review.final_grade, 1)

    def test_reviewed_case_leaves_queue(self):
        self.login(self.doctor)
        self.assertContains(self.client.get(reverse("screening:review_queue")), "Kamla Devi")
        self.client.post(self.url, {"agrees": "on"})
        self.assertNotContains(self.client.get(reverse("screening:review_queue")), "Review</a>")


class DashboardTests(NetraTestCase):
    def test_dashboard_counts(self):
        self.login(self.worker)
        make_screening(self)
        r = self.client.get(reverse("screening:dashboard"))
        self.assertEqual(r.context["screening_count"], 1)
        self.assertEqual(r.context["patient_count"], 1)


# ---------------------------------------------------------------------------
# Real-model backend (ONNX ensemble). Skipped when the model files are missing.
# ---------------------------------------------------------------------------
import unittest
from unittest import mock

from django.test import SimpleTestCase, override_settings

from .ml import onnx_backend


class GradeMappingTests(SimpleTestCase):
    def test_score_thresholds_map_to_grades(self):
        cases = {-0.5: 0, 0.0: 0, 0.7: 1, 1.2: 2, 2.4: 3, 3.4: 4, 6.0: 4}
        for score, grade in cases.items():
            self.assertEqual(onnx_backend._to_grade(score), grade, score)


class AutoBackendFallbackTests(NetraTestCase):
    @override_settings(DR_BACKEND="auto")
    def test_auto_falls_back_to_demo_when_model_files_missing(self):
        with mock.patch.object(onnx_backend, "weights_available", return_value=False):
            s, pred = make_screening(self)
        self.assertTrue(pred.is_demo)


@unittest.skipUnless(onnx_backend.weights_available(), "model files not downloaded (run manage.py fetch_model)")
@override_settings(DR_BACKEND="onnx")
class OnnxBackendTests(NetraTestCase):
    def test_predict_returns_valid_result(self):
        s, _ = make_screening(self)
        result = predict(s.image.path)
        self.assertIn(result.grade, range(5))
        self.assertIn(round(result.confidence * 5, 6) % 1, (0.0, 1.0))  # agreement is k/5
        self.assertEqual(result.model_version, onnx_backend.MODEL_VERSION)
        self.assertEqual(result.heatmap.size[0], 320)  # same size as the 320 x 320 upload

    def test_real_model_result_is_not_flagged_as_demo(self):
        _, pred = make_screening(self)
        self.assertFalse(pred.is_demo)
        self.assertTrue(pred.heatmap.name.endswith(".jpg"))

    def test_result_page_shows_research_notice_instead_of_demo_banner(self):
        self.login(self.worker)
        s, _ = make_screening(self)
        page = self.client.get(reverse("screening:result", args=[s.pk]))
        self.assertContains(page, "Research prototype")
        self.assertNotContains(page, "Demo mode")
