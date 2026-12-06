from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # exercises
    path("exercises/", views.ExerciseListView.as_view(), name="exercise_list"),
    path("exercises/add/", views.ExerciseCreateView.as_view(), name="exercise_add"),
    path("exercises/<int:pk>/", views.ExerciseDetailView.as_view(), name="exercise_detail"),
    path("exercises/<int:pk>/edit/", views.ExerciseUpdateView.as_view(), name="exercise_edit"),
    path("exercises/<int:pk>/delete/", views.ExerciseDeleteView.as_view(), name="exercise_delete"),

    # workout log
    path("log/", views.LogListView.as_view(), name="log_list"),
    path("log/add/", views.LogCreateView.as_view(), name="log_add"),
    path("log/<int:pk>/edit/", views.LogUpdateView.as_view(), name="log_edit"),
    path("log/<int:pk>/delete/", views.LogDeleteView.as_view(), name="log_delete"),
    path("dashboard/", views.dashboard, name="dashboard"),

    # accounts
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
]
