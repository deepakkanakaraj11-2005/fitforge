from django.contrib import admin

from .models import Category, Exercise, Profile, WorkoutLog


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "tagline")


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "level", "muscle_group", "created_at")
    list_filter = ("category", "level")
    search_fields = ("title", "muscle_group")


@admin.register(WorkoutLog)
class WorkoutLogAdmin(admin.ModelAdmin):
    list_display = ("user", "exercise", "sets", "reps", "weight_kg", "date")
    list_filter = ("date",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "height_cm", "weight_kg", "goal")
