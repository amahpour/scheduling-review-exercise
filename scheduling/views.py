from rest_framework import mixins, viewsets

from .models import Job, Offer
from .serializers import JobSerializer, OfferSerializer


class JobViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only jobs: the list, soonest first, and one job by id."""

    queryset = Job.objects.select_related("interpreter").order_by("starts_at")
    serializer_class = JobSerializer


class OfferViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    """Coordinators offer a job to an interpreter by creating an Offer.

    Also lists offers, newest first.
    """

    queryset = Offer.objects.select_related("job", "interpreter").order_by("-created_at")
    serializer_class = OfferSerializer
