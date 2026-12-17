"""Offer emails: the accept link, the email body and the send."""

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse


def accept_url(interpreter):
    """The full URL of an interpreter's accept link, built on SITE_URL.

    Each interpreter has one accept link. It always opens their newest open offer.
    """
    return settings.SITE_URL + reverse("accept-offer", args=[interpreter.accept_token])


def offer_email_body(offer):
    """The plain-text body of an offer email: the job, when it starts, how long it
    runs, the job's notes and the accept link."""
    job = offer.job
    # The start date and time, written out for the email.
    when = job.starts_at.strftime("%A, %B %d at %I:%M %p")
    return (
        f"Hi {offer.interpreter.name},\n\n"
        f"We have a {job.language} job for {job.client_name} on {when}, "
        f"for {job.duration_minutes} minutes.\n\n"
        f"{job.notes}\n\n"
        f"To accept it, click here: {accept_url(offer.interpreter)}\n"
    )


def send_offer_email(offer):
    """Email one offer to its interpreter. The subject names the language and the date."""
    send_mail(
        subject=f"Job offer: {offer.job.language} on {offer.job.starts_at:%b %d}",
        message=offer_email_body(offer),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[offer.interpreter.email],
    )
