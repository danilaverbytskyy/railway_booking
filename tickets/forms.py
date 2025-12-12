# tickets/forms.py
from django import forms

from .models import City


class TripSearchForm(forms.Form):
    """
    Форма поиска поездок.
    Можно указать дату туда и (опционально) дату обратно.
    """

    origin = forms.ModelChoiceField(
        label="Город отправления",
        queryset=City.objects.all(),
    )
    destination = forms.ModelChoiceField(
        label="Город прибытия",
        queryset=City.objects.all(),
    )
    departure_date = forms.DateField(
        label="Дата отправления",
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    return_date = forms.DateField(
        label="Дата возвращения",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    round_trip = forms.BooleanField(
        label="Туда и обратно",
        required=False,
        initial=False,
    )

    def clean(self):
        cleaned = super().clean()
        origin = cleaned.get("origin")
        destination = cleaned.get("destination")
        if origin and destination and origin == destination:
            raise forms.ValidationError("Город отправления и прибытия не могут совпадать.")
        return cleaned
