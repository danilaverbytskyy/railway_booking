# tickets/services.py
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import Trip, Seat, Booking


class BookingError(Exception):
    pass


@transaction.atomic
def create_booking(*, user, trip_id: int, seat_id: int, hold_minutes: int = 15) -> Booking:
    """
    Создаёт бронь места на рейс, если место свободно.
    Используем транзакцию и блокировку select_for_update, чтобы не было гонок.
    """
    trip = Trip.objects.select_for_update().get(id=trip_id)
    seat = Seat.objects.select_for_update().get(id=seat_id)

    now = timezone.now()

    # чистим просроченные брони на это же место
    Booking.objects.filter(
        trip=trip,
        seat=seat,
        is_confirmed=False,
        expires_at__lt=now,
    ).delete()

    # проверяем занятость
    exists_active = Booking.objects.select_for_update().filter(
        trip=trip,
        seat=seat,
        is_confirmed=True,
    ).exists()

    if exists_active:
        raise BookingError("Место уже занято")

    booking = Booking.objects.create(
        user=user,
        trip=trip,
        seat=seat,
        expires_at=now + timedelta(minutes=hold_minutes),
    )
    return booking
