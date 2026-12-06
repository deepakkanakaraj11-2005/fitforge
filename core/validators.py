"""Exp 7: upload validation (size + file type). ImageField also checks the file is a real image via Pillow."""
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

MAX_IMAGE_MB = 2
MAX_VIDEO_MB = 50

validate_image_ext = FileExtensionValidator(["jpg", "jpeg", "png", "webp"])
validate_video_ext = FileExtensionValidator(["mp4", "webm"])


def validate_image_size(f):
    if f.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f"Image is too large. Keep it under {MAX_IMAGE_MB} MB.")


def validate_video_size(f):
    if f.size > MAX_VIDEO_MB * 1024 * 1024:
        raise ValidationError(f"Video is too large. Keep it under {MAX_VIDEO_MB} MB.")
