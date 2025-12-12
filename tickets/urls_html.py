# tickets/urls_html.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.search_page, name="search-page"),
    path("trip/<int:trip_id>/", views.trip_detail, name="trip-detail"),
    path("trip/<int:trip_id>/seat/<int:seat_id>/book/", views.book_seat_view, name="book-seat"),
    path("my-bookings/", views.my_bookings_page, name="my-bookings-page"),
]
