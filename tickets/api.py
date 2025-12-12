# tickets/api.py
from datetime import datetime

from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response

from .models import Trip, Station, Booking
from .serializers import (
    StationSerializer,
    TripSerializer,
    BookingCreateSerializer,
    BookingSerializer,
)


class StationListView(generics.ListAPIView):
    queryset = Station.objects.all().order_by("name")
    serializer_class = StationSerializer
    permission_classes = [permissions.AllowAny]


class TripSearchView(generics.ListAPIView):
    serializer_class = TripSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        origin_code = self.request.query_params.get("origin")
        destination_code = self.request.query_params.get("destination")
        date_str = self.request.query_params.get("date")  # формат YYYY-MM-DD

        qs = Trip.objects.select_related("route__origin", "route__destination", "train")

        if origin_code:
            qs = qs.filter(route__origin__code__iexact=origin_code)
        if destination_code:
            qs = qs.filter(route__destination__code__iexact=destination_code)

        if date_str:
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d").date()
                qs = qs.filter(departure_time__date=date)
            except ValueError:
                pass

        return qs.order_by("departure_time")


class BookingCreateView(generics.CreateAPIView):
    serializer_class = BookingCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        output_serializer = BookingSerializer(booking)
        return Response(output_serializer.data, status=201)


class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related(
            "trip__route__origin",
            "trip__route__destination",
            "trip__train",
            "seat",
        ).order_by("-created_at")
