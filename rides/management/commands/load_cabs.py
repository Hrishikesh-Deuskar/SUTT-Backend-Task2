import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from rides.models import Cab, Destination


class Command(BaseCommand):

    help = "Load cabs from a CSV file."

    def add_arguments(self, parser):
        parser.add_argument(
            "csv_file",
            type=str,
            help="Path to the CSV file containing cab data."
        )

    def handle(self, *args, **options):

        csv_path = Path(options["csv_file"])

        if not csv_path.exists():
            self.stderr.write(
                self.style.ERROR(f"File not found: {csv_path}")
            )
            return

        created_count = 0
        skipped_count = 0

        with csv_path.open(mode="r", newline="", encoding="utf-8-sig") as file:

            reader = csv.DictReader(file)

            required_columns = {
                "driver_name",
                "destination",
                "travel_date",
                "time_slot",
                "capacity",
                "total_fare",
            }

            if not reader.fieldnames or not required_columns.issubset(
                set(reader.fieldnames)
            ):
                self.stderr.write(
                    self.style.ERROR(
                        "CSV is missing one or more required columns."
                    )
                )
                return

            for row_number, row in enumerate(reader, start=2):

                try:
                    driver_name = row["driver_name"].strip()
                    destination_name = row["destination"].strip()
                    travel_date = date.fromisoformat(
                        row["travel_date"].strip()
                    )
                    time_slot = row["time_slot"].strip()
                    capacity = int(row["capacity"])
                    total_fare = Decimal(row["total_fare"].strip())

                    if not driver_name or not destination_name:
                        raise ValueError("Driver and destination are required.")

                    if travel_date < timezone.localdate():
                        raise ValueError("Travel date cannot be in the past.")

                    if time_slot not in dict(Cab.TIME_SLOTS):
                        raise ValueError("Invalid time slot.")

                    if capacity <= 0:
                        raise ValueError("Capacity must be greater than zero.")

                    if not total_fare.is_finite() or total_fare < 0:
                        raise ValueError("Fare must be a valid non-negative number.")

                    destination, _ = Destination.objects.get_or_create(
                        name=destination_name
                    )

                    with transaction.atomic():

                        cab, created = Cab.objects.get_or_create(
                            driver_name=driver_name,
                            destination=destination,
                            travel_date=travel_date,
                            time_slot=time_slot,
                            capacity=capacity,
                            total_fare=total_fare,
                        )

                    if created:
                        created_count += 1
                        self.stdout.write(
                            self.style.SUCCESS(
                                f"Row {row_number}: Created cab for {driver_name}."
                            )
                        )
                    else:
                        skipped_count += 1
                        self.stdout.write(
                            f"Row {row_number}: Duplicate cab skipped."
                        )

                except (
                    ValueError,
                    KeyError,
                    InvalidOperation,
                    ValidationError,
                    IntegrityError,
                ) as error:

                    skipped_count += 1

                    self.stderr.write(
                        self.style.ERROR(
                            f"Row {row_number}: Skipped. {error}"
                        )
                    )

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"Finished. Created: {created_count}, Skipped: {skipped_count}"
            )
        )
