from django.db import models


class Interpreter(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.name


class Job(models.Model):
    """One appointment that needs an interpreter."""

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ASSIGNED = "assigned", "Assigned"
        CANCELLED = "cancelled", "Cancelled"

    client_name = models.CharField(max_length=200)
    language = models.CharField(max_length=100)
    starts_at = models.DateTimeField()
    timezone = models.CharField(
        max_length=64,
        default="America/Los_Angeles",
        help_text="Time zone of the place where the appointment happens.",
    )
    duration_minutes = models.PositiveIntegerField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    interpreter = models.ForeignKey(
        Interpreter,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="jobs",
    )

    def __str__(self):
        return f"{self.language} for {self.client_name} ({self.starts_at:%Y-%m-%d %H:%M} UTC)"


class Offer(models.Model):
    """A job offered to one interpreter. Several interpreters can be offered
    the same job; the first one to accept gets it."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="offers")
    interpreter = models.ForeignKey(Interpreter, on_delete=models.CASCADE, related_name="offers")
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["job", "interpreter"],
                name="one_offer_per_interpreter_per_job",
            ),
        ]

    def __str__(self):
        return f"{self.job} offered to {self.interpreter}"
