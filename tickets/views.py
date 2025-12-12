# tickets/views.py
from datetime import datetime, time

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View

from .forms import TripSearchForm
from .models import Trip, Ticket, TicketStatus


def _get_day_range(date_obj):
    """
    Получить границы суток [начало, конец] в текущем часовом поясе Django.
    Работает с zoneinfo (без tz.localize).
    """
    start = datetime.combine(date_obj, time.min)
    end = datetime.combine(date_obj, time.max)

    # Если datetime наивный — делаем aware в текущей таймзоне
    if timezone.is_naive(start):
        tz = timezone.get_current_timezone()
        start = timezone.make_aware(start, tz)
        end = timezone.make_aware(end, tz)

    return start, end


def search_page(request):
    """
    Главная страница поиска поездок.
    Поддерживает поездки туда и обратно.
    """
    form = TripSearchForm(request.GET or None)
    trips_there = []
    trips_back = []

    if form.is_valid():
        origin = form.cleaned_data["origin"]
        destination = form.cleaned_data["destination"]
        departure_date = form.cleaned_data["departure_date"]
        return_date = form.cleaned_data.get("return_date")
        round_trip = form.cleaned_data.get("round_trip", False)

        start, end = _get_day_range(departure_date)
        trips_there = (
            Trip.objects.filter(
                origin=origin,
                destination=destination,
                departure_time__range=(start, end),
                seats_available__gt=0,
            )
            .order_by("departure_time")
        )

        if round_trip and return_date:
            back_start, back_end = _get_day_range(return_date)
            trips_back = (
                Trip.objects.filter(
                    origin=destination,
                    destination=origin,
                    departure_time__range=(back_start, back_end),
                    seats_available__gt=0,
                )
                .order_by("departure_time")
            )

    context = {
        "form": form,
        "trips_there": trips_there,
        "trips_back": trips_back,
    }
    return render(request, "tickets/search.html", context)


class TripDetailView(View):
    """
    Подробная информация о поездке.
    """

    template_name = "tickets/trip_detail.html"

    def get(self, request, pk: int):
        trip = get_object_or_404(Trip, pk=pk)
        return render(request, self.template_name, {"trip": trip})


@login_required(login_url=reverse_lazy("login"))
@transaction.atomic
def buy_ticket(request, pk: int):
    """
    Покупка билета на выбранную поездку.
    Используем данные профиля пользователя (паспорт, ФИО, дата рождения).
    """
    trip = get_object_or_404(Trip, pk=pk)

    if trip.seats_available <= 0:
        messages.error(request, "На выбранную поездку не осталось свободных мест.")
        return redirect("search-page")

    user = request.user

    if request.method == "POST":
        # уменьшаем количество мест
        trip.seats_available -= 1
        trip.save(update_fields=["seats_available"])

        ticket = Ticket.objects.create(
            user=user,
            trip=trip,
            passenger_last_name=user.last_name,
            passenger_first_name=user.first_name,
            passenger_middle_name=user.middle_name,
            date_of_birth=user.date_of_birth,
            document_series=user.document_series,
            document_number=user.document_number,
        )

        messages.success(request, f"Билет успешно куплен (№{ticket.id}).")
        return redirect("my-tickets")

    return render(request, "tickets/buy_confirm.html", {"trip": trip})


class MyTicketsView(LoginRequiredMixin, View):
    """
    Страница с купленными пользователем билетами.
    """

    login_url = reverse_lazy("login")
    template_name = "tickets/my_tickets.html"

    def get(self, request):
        tickets = (
            Ticket.objects.select_related("trip", "trip__origin", "trip__destination")
            .filter(user=request.user)
            .order_by("-created_at")
        )
        return render(request, self.template_name, {"tickets": tickets})


@login_required(login_url=reverse_lazy("login"))
@transaction.atomic
def cancel_ticket(request, ticket_id: int):
    """
    Отказ от билета: меняем статус на 'cancelled' и возвращаем место в поездке.
    """
    ticket = get_object_or_404(Ticket, pk=ticket_id, user=request.user)

    if ticket.status == TicketStatus.CANCELLED:
        messages.info(request, "Этот билет уже отменён.")
        return redirect("my-tickets")

    if request.method == "POST":
        ticket.status = TicketStatus.CANCELLED
        ticket.save(update_fields=["status"])

        trip = ticket.trip
        trip.seats_available = min(trip.seats_available + 1, trip.seats_total)
        trip.save(update_fields=["seats_available"])

        messages.success(request, "Билет успешно отменён.")
        return redirect("my-tickets")

    return render(request, "tickets/cancel_confirm.html", {"ticket": ticket})
