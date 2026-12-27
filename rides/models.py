from django.db import models
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.utils import timezone

from accounts.models import StudentProfile


class Destination(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Cab(models.Model):

    TIME_SLOTS = [
        ("Morning", "Morning"),
        ("Afternoon", "Afternoon"),
        ("Evening", "Evening"),
        ("Night", "Night"),
    ]

    driver_name = models.CharField(max_length=100)

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="cabs"
    )

    travel_date = models.DateField()

    time_slot = models.CharField(
        max_length=20,
        choices=TIME_SLOTS
    )

    capacity = models.PositiveIntegerField()

    total_fare = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    is_dispatched = models.BooleanField(default=False)

    def clean(self):
        if self.travel_date and self.travel_date < timezone.localdate():
            raise ValidationError({
                "travel_date": "A cab cannot be scheduled for a past date."
            })

        if self.capacity is not None and self.capacity <= 0:
            raise ValidationError({
                "capacity": "Cab capacity must be greater than zero."
            })

        if self.total_fare is not None and self.total_fare < 0:
            raise ValidationError({
                "total_fare": "Fare cannot be negative."
            })

    def __str__(self):
        return f"{self.driver_name} - {self.destination} - {self.travel_date}"


class RideRequest(models.Model):

    TIME_SLOTS = Cab.TIME_SLOTS

    STATUS_CHOICES = [
        ("Waiting", "Waiting"),
        ("Assigned", "Assigned"),
        ("Cancelled", "Cancelled"),
    ]

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="ride_requests"
    )

    destination = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name="ride_requests"
    )

    cab = models.ForeignKey(
        Cab,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ride_requests"
    )

    travel_date = models.DateField()

    time_slot = models.CharField(
        max_length=20,
        choices=TIME_SLOTS
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Waiting"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "student",
                    "destination",
                    "travel_date",
                    "time_slot"
                ],
                condition=Q(status="Waiting"),
                name="unique_waiting_request_per_trip"
            )
        ]

    def clean(self):
        if self.travel_date and self.travel_date < timezone.localdate():
            raise ValidationError({
                "travel_date": "A ride request cannot be for a past date."
            })

    def __str__(self):
        return f"{self.student} - {self.destination} - {self.status}"
