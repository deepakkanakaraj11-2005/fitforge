"""python manage.py seed  ->  adds demo categories and 12 exercises (enough for 2 pages of pagination)."""
from django.core.management.base import BaseCommand

from core.models import Category, Exercise

CATEGORIES = {
    "Strength": ("Lift heavy, build muscle", "categories/strength.jpg"),
    "Cardio": ("Stamina that lasts", "categories/cardio.jpg"),
    "Yoga": ("Move well, recover better", "categories/yoga.jpg"),
    "HIIT": ("Short, hard, done", "categories/hiit.jpg"),
}

# Public YouTube workout videos are embedded from their creators' channels.
WORKOUT_VIDEOS = {
    "Barbell Back Squat": "https://www.youtube.com/watch?v=Im5wJLdudDg",
    "Steady-State Run": "https://www.youtube.com/watch?v=SoR_paZcyxA",
    "Sun Salutation": "https://www.youtube.com/watch?v=dAqQqmaI9vY",
    "Burpee": "https://www.youtube.com/watch?v=-3D4oCEt0RQ",
}

EXERCISES = [
    ("Barbell Back Squat", "Strength", "I", "Quads, glutes", "Bar on your upper back, sit down between your hips, keep your chest up and drive through your mid-foot."),
    ("Push-Up", "Strength", "B", "Chest, triceps", "Hands under shoulders, body in one line from head to heels. Lower until your chest nearly touches the floor."),
    ("Deadlift", "Strength", "A", "Back, hamstrings", "Hinge at the hips, keep the bar close to your legs and stand up by pushing the floor away."),
    ("Dumbbell Shoulder Press", "Strength", "B", "Shoulders", "Press the dumbbells overhead without arching your lower back, then lower under control."),
    ("Steady-State Run", "Cardio", "B", "Legs, heart", "Hold a pace where you can still speak in short sentences for 20 to 40 minutes."),
    ("Rowing Machine Intervals", "Cardio", "I", "Back, legs", "Row hard for 500 m, rest for 90 seconds, and repeat five times."),
    ("Jump Rope", "Cardio", "B", "Calves, shoulders", "Small hops, wrists doing the turning. Start with 30 seconds on and 30 off."),
    ("Sun Salutation", "Yoga", "B", "Full body", "A flowing sequence linking breath and movement to warm up the spine and hips."),
    ("Pigeon Pose", "Yoga", "I", "Hips, glutes", "Opens tight hips after long sitting or running. Hold for 60 seconds a side."),
    ("Burpee", "HIIT", "I", "Full body", "Squat, kick back to a plank, push-up, jump in and leap up. Keep a steady rhythm."),
    ("Mountain Climbers", "HIIT", "B", "Core, shoulders", "From a high plank, drive your knees to your chest quickly while keeping your hips low."),
    ("Kettlebell Swing", "HIIT", "A", "Glutes, back", "Snap your hips forward to float the bell to chest height. Your arms only guide it."),
]


class Command(BaseCommand):
    help = "Load demo data"

    def handle(self, *args, **options):
        cats = {}
        for name, (tag, image_path) in CATEGORIES.items():
            cats[name], _ = Category.objects.get_or_create(
                name=name,
                defaults={"tagline": tag, "image": image_path},
            )
            # Also fill images on categories created by an earlier seed run.
            if not cats[name].image:
                cats[name].tagline = tag
                cats[name].image = image_path
                cats[name].save(update_fields=["tagline", "image"])
        created = 0
        for title, cat, level, muscles, desc in EXERCISES:
            exercise, was_new = Exercise.objects.get_or_create(
                title=title,
                defaults={"category": cats[cat], "level": level, "muscle_group": muscles, "description": desc},
            )
            created += was_new
            # Reuse the matching category photo for exercise cards and details.
            changed = []
            if not exercise.image:
                exercise.image = cats[cat].image.name
                changed.append("image")
            if title in WORKOUT_VIDEOS and not exercise.video_url:
                exercise.video_url = WORKOUT_VIDEOS[title]
                changed.append("video_url")
            if changed:
                exercise.save(update_fields=changed)
        self.stdout.write(self.style.SUCCESS(f"Done. {created} new exercises added."))
