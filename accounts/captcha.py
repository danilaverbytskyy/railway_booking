# accounts/captcha.py
import requests
from typing import Tuple

from django.conf import settings


def verify_smartcaptcha(request) -> Tuple[bool, str]:
    """
    Проверка SmartCaptcha.
    Возвращает (ok, error_message).
    Если ключи не настроены — не валим пользователя.
    """
    token = request.POST.get("smart-token")

    if not settings.SMARTCAPTCHA_CLIENT_KEY or not settings.SMARTCAPTCHA_SERVER_KEY:
        return True, ""

    if not token:
        return False, "Подтвердите, что вы не робот."

    try:
        resp = requests.post(
            "https://smartcaptcha.yandexcloud.net/validate",
            data={
                "secret": settings.SMARTCAPTCHA_SERVER_KEY,
                "token": token,
                "ip": request.META.get("REMOTE_ADDR", ""),
            },
            timeout=2,
        )
        data = resp.json()
    except Exception:
        # по рекомендации Яндекса — сетевые ошибки трактуем как успех, чтобы не ломать живых юзеров
        return True, ""

    status = data.get("status")
    host = data.get("host", "")

    if status == "ok" and host:
        return True, ""
    return False, "Проверка защиты от ботов не пройдена."
