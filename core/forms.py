from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Exercise, Profile, WorkoutLog


class SignUpForm(UserCreationForm):
    """Exp 6: signup with a required, unique email."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    """Exp 7: profile image upload with validation."""

    class Meta:
        model = Profile
        fields = ("avatar", "height_cm", "weight_kg", "goal", "bio")
        widgets = {"avatar": forms.ClearableFileInput(attrs={"accept": "image/png,image/jpeg,image/webp"})}


class WorkoutLogForm(forms.ModelForm):
    class Meta:
        model = WorkoutLog
        fields = ("exercise", "date", "sets", "reps", "weight_kg", "notes")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    def clean_date(self):
        from datetime import date

        d = self.cleaned_data["date"]
        if d > date.today():
            raise forms.ValidationError("Date cannot be in the future.")
        return d


class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = (
            "title", "category", "level", "muscle_group", "description",
            "image", "video_url", "video_file",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}
