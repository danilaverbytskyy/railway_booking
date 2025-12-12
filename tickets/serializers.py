# tickets/serializers.py
from rest_framework import serializers
from .models import Station, Trip, Booking, Seat
from .services import create_booking, BookingError


class StationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Station
        fields = ["id", "code", "name"]


class TripSerializer(serializers.ModelSerializer):
    origin = serializers.CharField(source="route.origin.name")
    origin_code = serializers.CharField(source="route.origin.code")
    destination = serializers.CharField(source="route.destination.name")
    destination_code = serializers.CharField(source="route.destination.code")
    train_number = serializers.CharField(source="train.number")

    class Meta:
        model = Trip
        fields = [
            "id",
            "origin",
            "origin_code",
            "destination",
            "destination_code",
            "train_number",
            "departure_time",
            "arrival_time",
        ]


class BookingCreateSerializer(serializers.Serializer):
    trip_id = serializers.IntegerField()
    seat_id = serializers.IntegerField()

    def validate(self, attrs):
        request = self.context["request"]
        if not request.user.is_authenticated:
            raise serializers.ValidationError("Нужно авторизоваться")
        return attrs

    def create(self, validated_data):
        request = self.context["request"]
        user = request.user

        try:
            booking = create_booking(
                user=user,
                trip_id=validated_data["trip_id"],
                seat_id=validated_data["seat_id"],
            )
        except BookingError as e:
            raise serializers.ValidationError({"detail": str(e)})

        return booking


class BookingSerializer(serializers.ModelSerializer):
    trip = TripSerializer()
    seat_number = serializers.IntegerField(source="seat.seat_number")

    class Meta:
        model = Booking
        fields = ["id", "trip", "seat_number", "created_at", "expires_at", "is_confirmed"]
