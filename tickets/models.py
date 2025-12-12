# tickets/models.py
from django.conf import settings
from django.db import models


class City(models.Model):
    name = models.CharField("Город", max_length=100, unique=True)
    code = models.CharField("Код", max_length=10, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Город"
        verbose_name_plural = "Города"

    def __str__(self) -> str:
        return self.name


class Trip(models.Model):
    """
    Конкретный рейс поезда между двумя городами.
    """

    train_number = models.CharField("Номер поезда", max_length=20)
    origin = models.ForeignKey(
        City,
        on_delete=models.CASCADE,
        related_name="departures",
        verbose_name="Город отправления",
    )
    destination = models.ForeignKey(
        City,
        on_delete=models.CASCADE,
        related_name="arrivals",
        verbose_name="Город прибытия",
    )
    departure_time = models.DateTimeField("Дата и время отправления")
    arrival_time = models.DateTimeField("Дата и время прибытия")

    seats_total = models.PositiveIntegerField("Всего мест", default=50)
    seats_available = models.PositiveIntegerField("Свободных мест", default=50)

    base_price = models.DecimalField(
        "Стоимость билета",
        max_digits=8,
        decimal_places=2,
        help_text="В рублях",
    )

    class Meta:
        ordering = ["departure_time"]
        verbose_name = "Поездка"
        verbose_name_plural = "Поездки"

    def __str__(self) -> str:
        return f"{self.train_number}: {self.origin} → {self.destination} ({self.departure_time})"

    @property
    def duration(self):
        return self.arrival_time - self.departure_time


class TicketStatus(models.TextChoices):
    ACTIVE = "active", "Активный"
    CANCELLED = "cancelled", "Отменён"


class Ticket(models.Model):
    """
    Купленный пользователем билет на конкретную поездку.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tickets",
        verbose_name="Пользователь",
    )
    trip = models.ForeignKey(
        Trip,
        on_delete=models.PROTECT,
        related_name="tickets",
        verbose_name="Поездка",
    )

    passenger_last_name = models.CharField("Фамилия", max_length=150)
    passenger_first_name = models.CharField("Имя", max_length=150)
    passenger_middle_name = models.CharField(
        "Отчество",
        max_length=150,
        blank=True,
    )

    date_of_birth = models.DateField("Дата рождения", null=True, blank=True)

    document_series = models.CharField("Серия паспорта", max_length=20, blank=True)
    document_number = models.CharField("Номер паспорта", max_length=30, blank=True)

    status = models.CharField(
        "Статус",
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.ACTIVE,
    )

    created_at = models.DateTimeField(
        "Дата покупки",
        auto_now_add=True,
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Билет"
        verbose_name_plural = "Билеты"

    def __str__(self) -> str:
        return f"Билет #{self.id} {self.user} — {self.trip}"

    @property
    def is_active(self) -> bool:
        return self.status == TicketStatus.ACTIVE
