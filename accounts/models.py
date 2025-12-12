# accounts/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models


class DocumentType(models.TextChoices):
    RUSSIAN_PASSPORT = "rf_passport", "Паспорт РФ"
    FOREIGN_PASSPORT = "foreign_passport", "Загранпаспорт"
    BIRTH_CERTIFICATE = "birth_certificate", "Свидетельство о рождении"
    OTHER = "other", "Другой документ"


class User(AbstractUser):
    """
    Клиент сервиса ЖД-бронирования.
    """

    # Email теперь опциональный, мы не используем его при регистрации/входе
    email = models.EmailField("Email", blank=True, null=True)

    phone = models.CharField(
        "Телефон",
        max_length=20,
        unique=True,
        help_text="Номер телефона в международном формате, например +79991234567",
    )

    middle_name = models.CharField(
        "Отчество",
        max_length=150,
        blank=True,
    )

    date_of_birth = models.DateField(
        "Дата рождения",
        null=True,
        blank=True,
    )

    document_type = models.CharField(
        "Тип документа",
        max_length=32,
        choices=DocumentType.choices,
        default=DocumentType.RUSSIAN_PASSPORT,
    )

    document_series = models.CharField(
        "Серия документа",
        max_length=20,
        blank=True,
        help_text="Например, 1234",
    )

    document_number = models.CharField(
        "Номер документа",
        max_length=30,
        blank=True,
        help_text="Например, 567890",
    )

    citizenship = models.CharField(
        "Гражданство",
        max_length=100,
        default="Россия",
    )

    is_verified = models.BooleanField(
        "Документы проверены",
        default=False,
        help_text="Ставится после ручной проверки данных",
    )

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self) -> str:
        full_name = self.get_full_name().strip()
        return full_name or self.phone or self.username
