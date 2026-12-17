"""URLs for the scheduling app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

# The DRF router serves /api/jobs/ and /api/offers/, plus an index at /api/.
router = DefaultRouter()
router.register("jobs", views.JobViewSet)
router.register("offers", views.OfferViewSet)

urlpatterns = [
    path("api/", include(router.urls)),
    path("offers/accept/<uuid:token>/", views.accept_offer, name="accept-offer"),
]
