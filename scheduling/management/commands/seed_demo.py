"""`python manage.py seed_demo`: replace all data with a small, made-up set."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from scheduling.models import Interpreter, Job, Offer

PACIFIC = ZoneInfo("America/Los_Angeles")
EASTERN = ZoneInfo("America/New_York")


def next_weekday(weekday, after):
    """The first date after `after` that falls on `weekday` (Monday is 0)."""
    days = (weekday - after.weekday()) % 7 or 7
    return after + timedelta(days=days)


def local(day, hour, tz):
    """`day` at `hour` o'clock in the time zone `tz`, as an aware datetime."""
    return datetime.combine(day, time(hour), tzinfo=tz)


class Command(BaseCommand):
    """Wipes interpreters, jobs and offers, then loads the demo set."""

    help = "Replace everything in the database with a small, made-up data set."

    @transaction.atomic
    def handle(self, *args, **options):
        # Start from an empty database.
        Offer.objects.all().delete()
        Job.objects.all().delete()
        Interpreter.objects.all().delete()

        ana = Interpreter.objects.create(name="Ana Souza", email="ana@example.com")
        ben = Interpreter.objects.create(name="Ben Carter", email="ben@example.com")
        chen = Interpreter.objects.create(name="Chen Wei", email="chen@example.com")

        # The demo week starts on the next Tuesday, Pacific time.
        tuesday = next_weekday(1, timezone.localdate(timezone=PACIFIC))

        # A weekly series: the same patient every Tuesday at 9 AM, offered to Ana.
        for week in range(3):
            job = Job.objects.create(
                client_name="Valley Family Clinic",
                language="Portuguese",
                starts_at=local(tuesday + timedelta(weeks=week), 9, PACIFIC),
                timezone="America/Los_Angeles",
                duration_minutes=60,
                notes="Weekly follow-up. Check in at the front desk.",
            )
            Offer.objects.create(job=job, interpreter=ana)

        # A deposition in New York, offered to two interpreters.
        deposition = Job.objects.create(
            client_name="Harbor Legal LLP",
            language="Mandarin",
            starts_at=local(tuesday + timedelta(days=1), 14, EASTERN),
            timezone="America/New_York",
            duration_minutes=180,
            notes="Conference room on floor 12.",
        )
        Offer.objects.create(job=deposition, interpreter=ben)
        Offer.objects.create(job=deposition, interpreter=chen)

        # A job that is already assigned.
        Job.objects.create(
            client_name="County Superior Court",
            language="Spanish",
            starts_at=local(tuesday + timedelta(days=2), 8, PACIFIC),
            timezone="America/Los_Angeles",
            duration_minutes=240,
            status=Job.Status.ASSIGNED,
            interpreter=ben,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {Interpreter.objects.count()} interpreters, "
                f"{Job.objects.count()} jobs and {Offer.objects.count()} offers."
            )
        )
