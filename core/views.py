"""Exp 4-8: views, templates, CRUD, auth, uploads and pagination."""
from datetime import date, timedelta
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ExerciseForm, ProfileForm, SignUpForm, WorkoutLogForm
from .models import Category, Exercise, Profile, WorkoutLog


# ---------- helpers ----------
class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class OwnerQuerysetMixin(LoginRequiredMixin):
    """Users can only see and change their own workout logs."""

    def get_queryset(self):
        return WorkoutLog.objects.filter(user=self.request.user).select_related("exercise")


class KeepFiltersMixin:
    """Adds ?q=...&category=... back onto pagination links (Exp 8)."""

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        params = {k: v for k, v in self.request.GET.items() if k != "page" and v}
        ctx["qs"] = urlencode(params)
        return ctx


# ---------- public pages ----------
def home(request):
    return render(request, "core/home.html", {
        "categories": Category.objects.all()[:4],
        "featured": Exercise.objects.select_related("category")[:4],
        "workout_videos": Exercise.objects.exclude(video_url="").select_related("category")[:4],
        "exercise_count": Exercise.objects.count(),
    })


class ExerciseListView(KeepFiltersMixin, ListView):
    model = Exercise
    template_name = "core/exercise_list.html"
    context_object_name = "exercises"
    paginate_by = 6  # Exp 8

    def get_queryset(self):
        qs = Exercise.objects.select_related("category")
        q = self.request.GET.get("q", "").strip()
        cat = self.request.GET.get("category", "")
        level = self.request.GET.get("level", "")
        if q:
            qs = qs.filter(title__icontains=q) | qs.filter(muscle_group__icontains=q)
        if cat.isdigit():
            qs = qs.filter(category_id=int(cat))
        if level in dict(Exercise.LEVELS):
            qs = qs.filter(level=level)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.all()
        ctx["levels"] = Exercise.LEVELS
        ctx["q"] = self.request.GET.get("q", "")
        ctx["sel_category"] = self.request.GET.get("category", "")
        ctx["sel_level"] = self.request.GET.get("level", "")
        return ctx


class ExerciseDetailView(DetailView):
    model = Exercise
    template_name = "core/exercise_detail.html"


class ExerciseCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Exercise
    form_class = ExerciseForm
    template_name = "core/form_page.html"
    success_message = "Exercise added."
    extra_context = {"title": "Add an exercise", "multipart": True}

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class ExerciseUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Exercise
    form_class = ExerciseForm
    template_name = "core/form_page.html"
    success_message = "Exercise updated."
    extra_context = {"title": "Edit exercise", "multipart": True}


class ExerciseDeleteView(StaffRequiredMixin, DeleteView):
    model = Exercise
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("exercise_list")

    def form_valid(self, form):
        messages.success(self.request, "Exercise deleted.")
        return super().form_valid(form)


# ---------- workout log CRUD (Exp 5 / 10) ----------
class LogListView(KeepFiltersMixin, OwnerQuerysetMixin, ListView):
    template_name = "core/log_list.html"
    context_object_name = "logs"
    paginate_by = 8  # Exp 8


class LogCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    form_class = WorkoutLogForm
    template_name = "core/form_page.html"
    success_url = reverse_lazy("log_list")
    success_message = "Workout logged."
    extra_context = {"title": "Log a workout"}

    def get_initial(self):
        initial = super().get_initial()
        ex = self.request.GET.get("exercise")
        if ex and ex.isdigit():
            initial["exercise"] = int(ex)
        return initial

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class LogUpdateView(OwnerQuerysetMixin, SuccessMessageMixin, UpdateView):
    form_class = WorkoutLogForm
    template_name = "core/form_page.html"
    success_url = reverse_lazy("log_list")
    success_message = "Workout updated."
    extra_context = {"title": "Edit workout"}


class LogDeleteView(OwnerQuerysetMixin, DeleteView):
    template_name = "core/confirm_delete.html"
    success_url = reverse_lazy("log_list")

    def form_valid(self, form):
        messages.success(self.request, "Workout deleted.")
        return super().form_valid(form)


# ---------- dashboard ----------
@login_required
def dashboard(request):
    logs = WorkoutLog.objects.filter(user=request.user).select_related("exercise")
    today = date.today()

    dates = set(logs.values_list("date", flat=True))
    streak, day = 0, today
    if day not in dates:
        day -= timedelta(days=1)
    while day in dates:
        streak += 1
        day -= timedelta(days=1)

    labels, values = [], []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime("%d %b"))
        values.append(sum(l.volume for l in logs if l.date == d))

    return render(request, "core/dashboard.html", {
        "total_sessions": logs.count(),
        "total_volume": round(sum(l.volume for l in logs)),
        "week_sessions": logs.filter(date__gte=today - timedelta(days=6)).count(),
        "streak": streak,
        "recent": logs[:5],
        "chart_labels": labels,
        "chart_values": values,
        "profile": Profile.objects.get_or_create(user=request.user)[0],
    })


# ---------- auth (Exp 6) ----------
def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to FitForge! Add your details on your profile.")
        return redirect("profile_edit")
    return render(request, "registration/signup.html", {"form": form})


# ---------- profile + image upload (Exp 7) ----------
@login_required
def profile(request):
    prof, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "core/profile.html", {"profile": prof})


@login_required
def profile_edit(request):
    prof, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=prof)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("profile")
    return render(request, "core/form_page.html", {
        "form": form, "title": "Edit profile", "multipart": True,
    })
