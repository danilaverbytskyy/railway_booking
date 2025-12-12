# tickets/management/commands/load_demo_trips.py
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from tickets.models import City, Trip


class Command(BaseCommand):
    help = "Создаёт демо-города и ЖД-поездки по России на год вперёд"

    def handle(self, *args, **options):
        cities_data = [
            ("Москва", "MOW"),
            ("Санкт-Петербург", "SPB"),
            ("Казань", "KZN"),
            ("Нижний Новгород", "GOJ"),
            ("Екатеринбург", "SVX"),
            ("Новосибирск", "OVB"),
            ("Сочи", "AER"),
            ("Самара", "KUF"),
            ("Ростов-на-Дону", "ROV"),
            ("Краснодар", "KRR"),
        ]

        city_objs = {}
        for name, code in cities_data:
            city, _ = City.objects.get_or_create(name=name, code=code)
            city_objs[code] = city

        now = timezone.now()
        # базовый день – сегодняшнее утро, от него будем считать смещения
        base_day = now.replace(hour=8, minute=0, second=0, microsecond=0)

        # Описание маршрутов:
        # train_number, origin_code, dest_code, dep_hour_offset, duration_hours, price, frequency_days
        # frequency_days ∈ {1, 2, 3, 5, 7}
        routes = [
            # Москва — Санкт-Петербург (часто)
            ("002А", "MOW", "SPB", 4,  8, 3500, 1),  # каждый день
            ("016А", "MOW", "SPB", 6,  9, 2700, 2),  # раз в 2 дня
            ("003А", "SPB", "MOW", 4,  8, 3500, 1),
            ("017А", "SPB", "MOW", 6,  9, 2700, 2),

            # Москва — Казань
            ("024Г", "MOW", "KZN", 10, 12, 4200, 3),  # раз в 3 дня
            ("025Г", "KZN", "MOW", 10, 12, 4200, 3),

            # Москва — Нижний Новгород
            ("070Ч", "MOW", "GOJ", 7,  4, 1800, 1),  # каждый день
            ("071Ч", "GOJ", "MOW", 7,  4, 1800, 1),

            # Москва — Екатеринбург
            ("060Ы", "MOW", "SVX", 12, 20, 7800, 5),  # раз в 5 дней
            ("061Ы", "SVX", "MOW", 12, 20, 7800, 5),

            # Москва — Сочи
            ("104С", "MOW", "AER", 9,  18, 6500, 2),
            ("105С", "AER", "MOW", 9,  18, 6500, 2),

            # Москва — Самара
            ("050Ж", "MOW", "KUF", 8,  15, 4300, 3),
            ("051Ж", "KUF", "MOW", 8,  15, 4300, 3),

            # Москва — Ростов-на-Дону
            ("108Ю", "MOW", "ROV", 14, 16, 5200, 7),  # раз в неделю
            ("109Ю", "ROV", "MOW", 14, 16, 5200, 7),

            # Москва — Краснодар
            ("120Э", "MOW", "KRR", 13, 18, 5600, 3),
            ("121Э", "KRR", "MOW", 13, 18, 5600, 3),

            # Краснодар — Сочи (курортное направление)
            ("802С", "KRR", "AER", 8,  4, 2100, 1),   # каждый день
            ("803С", "AER", "KRR", 18, 4, 2100, 1),
        ]

        days_ahead = 365  # генерируем рейсы на год вперёд
        created = 0

        for day_offset in range(0, days_ahead):
            current_day = base_day + timedelta(days=day_offset)

            for (
                train,
                orig_code,
                dest_code,
                dep_hour_offset,
                duration_hours,
                price,
                frequency_days,
            ) in routes:
                # создаём рейс только если этот день подходит по частоте
                if day_offset % frequency_days != 0:
                    continue

                origin = city_objs[orig_code]
                destination = city_objs[dest_code]

                departure = current_day + timedelta(hours=dep_hour_offset)
                arrival = departure + timedelta(hours=duration_hours)

                obj, created_flag = Trip.objects.get_or_create(
                    train_number=train,
                    origin=origin,
                    destination=destination,
                    departure_time=departure,
                    defaults={
                        "arrival_time": arrival,
                        "seats_total": 80,
                        "seats_available": 80,
                        "base_price": price,
                    },
                )
                if created_flag:
                    created += 1

        self.stdout.write(self.style.SUCCESS(f"Создано {created} поездок на ближайший год."))
