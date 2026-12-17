from django.core.management.base import BaseCommand
from django.utils import timezone

from scheduling.emails import send_offer_email
from scheduling.models import Job, Offer


class Command(BaseCommand):
    """Email every offer that has not been sent yet. Runs every 5 minutes."""

    help = "Email interpreters the offers they have not been sent yet. Scheduled every 5 minutes."

    def handle(self, *args, **options):
        # Offers not yet emailed or accepted, for jobs that are still open.
        offers = Offer.objects.filter(
            sent_at__isnull=True,
            accepted_at__isnull=True,
            job__status=Job.Status.OPEN,
        ).select_related("job", "interpreter")

        # Email each offer and keep its id.
        sent = []
        for offer in offers:
            send_offer_email(offer)
            sent.append(offer.id)

        # Record when the offers were sent.
        Offer.objects.filter(id__in=sent).update(sent_at=timezone.now())
        self.stdout.write(f"Sent {len(sent)} offer emails.")
