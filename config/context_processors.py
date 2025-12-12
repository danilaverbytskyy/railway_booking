from django.conf import settings


def smartcaptcha(request):
    return {
        "SMARTCAPTCHA_CLIENT_KEY": settings.SMARTCAPTCHA_CLIENT_KEY,
    }
