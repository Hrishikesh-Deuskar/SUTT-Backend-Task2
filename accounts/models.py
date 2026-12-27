from django.db import models
from django.conf import settings
from django.utils import timezone


class StudentProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    phone_number = models.CharField(max_length=15)

    hostel = models.CharField(max_length=50)

    @property
    def joining_year(self):
        """
        Extracts the year in which the student joined BITS
        from their BITS email address.
        Example: f2026XXXX@pilani.bits-pilani.ac.in
        """

        email = self.user.email.lower()
        email_prefix = email.split("@")[0]

        if (
            len(email_prefix) >= 5
            and email_prefix[0] == "f"
            and email_prefix[1:5].isdigit()
        ):
            return int(email_prefix[1:5])

        raise ValueError("Invalid BITS email format.")

    @property
    def academic_year(self):
        """
        Calculates the student's current academic year.
        The academic year begins in August.
        """

        today = timezone.localdate()

        if today.month >= 8:
            academic_year_start = today.year
        else:
            academic_year_start = today.year - 1

        return academic_year_start - self.joining_year + 1

    def __str__(self):
        return self.user.email
