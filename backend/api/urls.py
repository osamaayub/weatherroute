from django.urls import path

from .views import analyze_trip, health


urlpatterns = [
    path("health/", health),
    path("trips/analyze/", analyze_trip),
]
