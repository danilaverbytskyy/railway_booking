# tickets/urls.py
from django.urls import path

from .views import (
    search_page,
    TripDetailView,
    buy_ticket,
    MyTicketsView,
    cancel_ticket,
)

urlpatterns = [
    path("", search_page, name="search-page"),
    path("trip/<int:pk>/", TripDetailView.as_view(), name="trip-detail"),
    path("trip/<int:pk>/buy/", buy_ticket, name="trip-buy"),
    path("my-tickets/", MyTicketsView.as_view(), name="my-tickets"),
    path("ticket/<int:ticket_id>/cancel/", cancel_ticket, name="ticket-cancel"),
]
