from rest_framework import serializers

from .models import Job, Offer


class JobSerializer(serializers.ModelSerializer):
    interpreter_name = serializers.CharField(source="interpreter.name", default=None, read_only=True)

    class Meta:
        model = Job
        fields = [
            "id",
            "client_name",
            "language",
            "starts_at",
            "timezone",
            "duration_minutes",
            "notes",
            "status",
            "interpreter_name",
        ]


class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = ["id", "job", "interpreter", "created_at", "accepted_at"]
        read_only_fields = ["created_at", "accepted_at"]
