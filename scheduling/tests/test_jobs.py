from datetime import datetime
from zoneinfo import ZoneInfo

from django.test import TestCase
from rest_framework.test import APIClient

from scheduling.models import Interpreter, Job, Offer

PACIFIC = ZoneInfo("America/Los_Angeles")


class JobApiTests(TestCase):
    """The jobs and offers API."""

    def setUp(self):
        """One interpreter and two jobs: an open one, and an earlier one assigned to her."""
        self.api = APIClient()
        self.ana = Interpreter.objects.create(name="Ana Souza", email="ana@example.com")
        self.later = Job.objects.create(
            client_name="Valley Family Clinic",
            language="Portuguese",
            starts_at=datetime(2030, 1, 8, 9, tzinfo=PACIFIC),
            duration_minutes=60,
        )
        self.earlier = Job.objects.create(
            client_name="Harbor Legal LLP",
            language="Mandarin",
            starts_at=datetime(2030, 1, 7, 14, tzinfo=PACIFIC),
            duration_minutes=180,
            status=Job.Status.ASSIGNED,
            interpreter=self.ana,
        )

    def test_jobs_are_listed_soonest_first(self):
        """GET /api/jobs/ lists jobs by start time and names the assigned interpreter."""
        response = self.api.get("/api/jobs/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([job["id"] for job in response.json()], [self.earlier.id, self.later.id])
        self.assertEqual(response.json()[0]["interpreter_name"], "Ana Souza")

    def test_a_coordinator_can_offer_a_job(self):
        """POST /api/offers/ creates an offer."""
        response = self.api.post(
            "/api/offers/", {"job": self.later.id, "interpreter": self.ana.id}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Offer.objects.filter(job=self.later, interpreter=self.ana).exists())

    def test_a_job_is_offered_to_an_interpreter_only_once(self):
        """Offering the same job to the same interpreter again is refused with a 400."""
        Offer.objects.create(job=self.later, interpreter=self.ana)
        response = self.api.post(
            "/api/offers/", {"job": self.later.id, "interpreter": self.ana.id}, format="json"
        )
        self.assertEqual(response.status_code, 400)
