from datetime import datetime
from io import StringIO
from zoneinfo import ZoneInfo

from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from scheduling.models import Interpreter, Job, Offer

PACIFIC = ZoneInfo("America/Los_Angeles")


class OfferEmailTests(TestCase):
    """Offer emails and the accept link."""

    def setUp(self):
        """One interpreter, Ana, with one open offer."""
        self.ana = Interpreter.objects.create(name="Ana Souza", email="ana@example.com")
        self.job = Job.objects.create(
            client_name="Valley Family Clinic",
            language="Portuguese",
            starts_at=datetime(2030, 1, 8, 9, tzinfo=PACIFIC),
            duration_minutes=60,
        )
        self.offer = Offer.objects.create(job=self.job, interpreter=self.ana)

    def send_offers(self):
        """Run the send_offers command, discarding its output."""
        call_command("send_offers", stdout=StringIO())

    def test_each_unsent_offer_is_emailed(self):
        """send_offers emails an unsent offer to its interpreter, with her accept link."""
        self.send_offers()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ana@example.com"])
        self.assertIn(str(self.ana.accept_token), mail.outbox[0].body)

    def test_an_offer_is_emailed_only_once(self):
        """Running send_offers twice sends the offer once."""
        self.send_offers()
        self.send_offers()
        self.assertEqual(len(mail.outbox), 1)

    def test_the_accept_link_books_the_interpreter(self):
        """Opening Ana's accept link books her on the job."""
        response = self.client.get(reverse("accept-offer", args=[self.ana.accept_token]))
        self.assertEqual(response.status_code, 200)
        self.job.refresh_from_db()
        self.assertEqual(self.job.interpreter, self.ana)
        self.assertEqual(self.job.status, Job.Status.ASSIGNED)

    def test_an_unknown_link_is_not_found(self):
        """An accept link with an unknown token answers 404."""
        response = self.client.get("/offers/accept/00000000-0000-0000-0000-000000000000/")
        self.assertEqual(response.status_code, 404)
