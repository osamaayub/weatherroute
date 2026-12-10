from django.urls import path

from .views import analyze_trip, health, refresh_trip_forecast


urlpatterns = [
    path("health/", health),
    path("trips/analyze/", analyze_trip),
    path("trips/forecast/", refresh_trip_forecast),
]
