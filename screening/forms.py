from django import forms
from PIL import Image, UnidentifiedImageError

from netra.forms import BootstrapMixin

from .models import Review, Screening

MAX_IMAGE_MB = 8


class ScreeningUploadForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Screening
        fields = ["eye", "image"]
        labels = {"image": "Retinal (fundus) photo"}
        widgets = {"image": forms.ClearableFileInput(attrs={"accept": "image/*", "capture": "environment"})}

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > MAX_IMAGE_MB * 1024 * 1024:
            raise forms.ValidationError(f"Image is too large (max {MAX_IMAGE_MB} MB).")
        try:
            with Image.open(image) as img:
                fmt, size = img.format, img.size
                img.verify()
        except (UnidentifiedImageError, OSError):
            raise forms.ValidationError("This file is not a valid image.")
        if fmt not in ("JPEG", "PNG"):
            raise forms.ValidationError("Please upload a JPEG or PNG photo.")
        if min(size) < 224:
            raise forms.ValidationError("Photo is too small. Use at least 224 x 224 pixels.")
        image.seek(0)
        return image


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ["agrees", "final_grade", "notes"]
        labels = {"agrees": "I agree with the AI grade", "final_grade": "My grade (if different)"}
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, prediction, **kwargs):
        super().__init__(*args, **kwargs)
        self.prediction = prediction
        self.fields["final_grade"].required = False

    def clean(self):
        data = super().clean()
        if data.get("agrees"):
            data["final_grade"] = self.prediction.grade
        elif data.get("final_grade") in (None, ""):
            self.add_error("final_grade", "Choose your grade when you do not agree.")
        elif data["final_grade"] == self.prediction.grade:
            self.add_error("final_grade", "This matches the AI grade. Tick 'I agree' instead.")
        return data
