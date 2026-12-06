"""Exp 5: models used for CRUD through the Django ORM."""
from datetime import date
from urllib.parse import parse_qs, urlparse

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from .validators import (
    validate_image_ext,
    validate_image_size,
    validate_video_ext,
    validate_video_size,
)


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    tagline = models.CharField(max_length=120, blank=True)
    image = models.ImageField(
        upload_to="categories/", blank=True, validators=[validate_image_ext, validate_image_size]
    )

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Exercise(models.Model):
    LEVELS = [("B", "Beginner"), ("I", "Intermediate"), ("A", "Advanced")]

    title = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="exercises")
    level = models.CharField(max_length=1, choices=LEVELS, default="B")
    muscle_group = models.CharField(max_length=60, blank=True)
    description = models.TextField()
    image = models.ImageField(
        upload_to="exercises/", blank=True, validators=[validate_image_ext, validate_image_size]
    )
    video_url = models.URLField(blank=True, help_text="Optional YouTube link (watch or youtu.be).")
    video_file = models.FileField(
        upload_to="exercise_videos/",
        blank=True,
        validators=[validate_video_ext, validate_video_size],
        help_text="Optional mp4/webm up to 50 MB. Used instead of the YouTube link if both are set.",
    )
    created_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("exercise_detail", args=[self.pk])

    @property
    def embed_url(self):
        """Turn a normal YouTube link into an embeddable one."""
        if not self.video_url:
            return ""
        u = urlparse(self.video_url)
        host = u.netloc.replace("www.", "")
        vid = ""
        if host == "youtu.be":
            vid = u.path.lstrip("/")
        elif host.endswith("youtube.com"):
            if u.path == "/watch":
                vid = parse_qs(u.query).get("v", [""])[0]
            elif u.path.startswith(("/embed/", "/shorts/")):
                vid = u.path.split("/")[2]
        return f"https://www.youtube.com/embed/{vid}" if vid else ""


class WorkoutLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="logs")
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="logs")
    sets = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(50)])
    reps = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(500)])
    weight_kg = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(500)])
    date = models.DateField(default=date.today)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.user.username}: {self.exercise.title} on {self.date}"

    @property
    def volume(self):
        return round(self.sets * self.reps * self.weight_kg, 1)


class Profile(models.Model):
    GOALS = [
        ("", "No goal yet"),
        ("muscle", "Build muscle"),
        ("lose", "Lose weight"),
        ("stamina", "Improve stamina"),
        ("flex", "Stay flexible"),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(
        upload_to="avatars/", blank=True, validators=[validate_image_ext, validate_image_size]
    )
    height_cm = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(100), MaxValueValidator(250)]
    )
    weight_kg = models.FloatField(
        null=True, blank=True, validators=[MinValueValidator(25), MaxValueValidator(300)]
    )
    goal = models.CharField(max_length=10, choices=GOALS, blank=True)
    bio = models.CharField(max_length=160, blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def bmi(self):
        if self.height_cm and self.weight_kg:
            return round(self.weight_kg / ((self.height_cm / 100) ** 2), 1)
        return None

    @property
    def bmi_category(self):
        b = self.bmi
        if b is None:
            return ""
        if b < 18.5:
            return "Underweight"
        if b < 25:
            return "Healthy range"
        if b < 30:
            return "Overweight"
        return "Obese range"
