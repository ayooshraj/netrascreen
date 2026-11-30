from io import BytesIO

from django.core.files.base import ContentFile

from .ml.predictor import predict
from .models import Prediction


def run_screening(screening):
    """Run the model on a saved Screening and store the Prediction plus its heatmap."""
    result = predict(screening.image.path)

    buffer = BytesIO()
    result.heatmap.save(buffer, format="JPEG", quality=88)

    prediction = Prediction(
        screening=screening,
        grade=result.grade,
        confidence=result.confidence,
        model_version=result.model_version,
    )
    prediction.heatmap.save(f"heatmap_{screening.pk}.jpg", ContentFile(buffer.getvalue()), save=False)
    prediction.save()
    return prediction
