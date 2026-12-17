from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import mixins, viewsets

from .models import Interpreter, Job, Offer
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


def accept_offer(request, token):
    """The one-click link from the offer email, at /offers/accept/<token>/.

    Finds the interpreter by the token in the link, takes their newest offer that
    has not been accepted, marks it accepted and books the interpreter on that
    offer's job. Answers 404 when the token is unknown or no offer is open.
    """
    interpreter = get_object_or_404(Interpreter, accept_token=token)
    # Their newest offer that has not been accepted.
    offer = (
        interpreter.offers.filter(accepted_at__isnull=True)
        .select_related("job")
        .order_by("-created_at")
        .first()
    )
    if offer is None:
        return HttpResponse("You have no open offers right now.", status=404)

    # Mark the offer accepted.
    offer.accepted_at = timezone.now()
    offer.save(update_fields=["accepted_at"])

    # Book the interpreter on the job.
    job = offer.job
    job.interpreter = interpreter
    job.status = Job.Status.ASSIGNED
    job.save(update_fields=["interpreter", "status"])

    return HttpResponse(f"Thanks, {interpreter.name}. You are booked: {job}.")
