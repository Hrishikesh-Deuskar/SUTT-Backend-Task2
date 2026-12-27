from django.contrib import admin
from .models import Destination, Cab, RideRequest


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Cab)
class CabAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "driver_name",
        "destination",
        "travel_date",
        "time_slot",
        "capacity",
        "total_fare",
        "is_dispatched",
    )

    list_filter = ("destination", "travel_date", "time_slot", "is_dispatched")

    search_fields = ("driver_name", "destination__name")


@admin.action(description="Cancel selected waiting ride requests")
def cancel_waiting_requests(modeladmin, request, queryset):
    updated_count = queryset.filter(status="Waiting").update(
        status="Cancelled"
    )

    modeladmin.message_user(
        request,
        f"{updated_count} waiting ride request(s) cancelled."
    )


@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "destination",
        "travel_date",
        "time_slot",
        "status",
        "cab",
        "created_at",
    )

    list_filter = ("status", "destination", "travel_date", "time_slot")

    search_fields = (
        "student__user__email",
        "destination__name",
    )

    actions = [cancel_waiting_requests]
