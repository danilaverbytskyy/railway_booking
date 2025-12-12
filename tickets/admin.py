# tickets/admin.py
from django.contrib import admin

from .models import City, Trip, Ticket


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = (
        "train_number",
        "origin",
        "destination",
        "departure_time",
        "arrival_time",
        "seats_available",
        "base_price",
    )
    list_filter = ("origin", "destination")
    search_fields = ("train_number",)
    autocomplete_fields = ("origin", "destination")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "trip",
        "passenger_last_name",
        "passenger_first_name",
        "status",
        "created_at",
    )
    list_filter = ("status", "trip__origin", "trip__destination")
    search_fields = (
        "user__phone",
        "user__last_name",
        "user__first_name",
        "trip__train_number",
    )
    # убрали user из autocomplete_fields, чтобы не требовался зарегистрированный UserAdmin
    autocomplete_fields = ("trip",)
