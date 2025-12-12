# accounts/captcha.py
import json
from typing import Tuple

import requests
from django.conf import settings


def verify_smartcaptcha(request) -> Tuple[bool, str]:
    """
    Возвращает (ok, error_message).
    Если SmartCaptcha не настроена (нет ключей) — пропускаем проверку.
    """
    token = request.POST.get("smart-token")
    if not settings.SMARTCAPTCHA_CLIENT_KEY or not settings.SMARTCAPTCHA_SERVER_KEY:
        # в dev-режиме без настроек просто не валим пользователя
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
        # Официальная рекомендация: сетевые/HTTP-ошибки трактовать как ok,
        # чтобы не валить живых пользователей.
        return True, ""

    status = data.get("status")
    host = data.get("host", "")

    if status == "ok" and host:
        return True, ""
    else:
        return False, "Проверка защиты от ботов не пройдена."
