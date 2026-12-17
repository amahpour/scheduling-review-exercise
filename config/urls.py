"""Root URLs. Every route lives in the scheduling app."""

from django.urls import include, path

urlpatterns = [
    path("", include("scheduling.urls")),
]
