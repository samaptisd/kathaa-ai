from django.conf import settings

from accounts.models import UserSettings

from .utils import get_user_settings


STEPS = [
    (1, "Upload"),
    (2, "Analyze"),
    (3, "Greet"),
    (4, "Read"),
    (5, "Correct"),
    (6, "Explain"),
    (7, "Quiz"),
    (8, "Score"),
    (9, "Homework"),
    (10, "Day-2"),
    (11, "HW check"),
    (12, "Test"),
]


def preferences(request):
    prefs = get_user_settings(request.user)
    if prefs:
        theme = prefs.theme
    else:
        theme = request.COOKIES.get("kathaa_theme", UserSettings.Theme.BLACK)
        if theme not in UserSettings.Theme.values:
            theme = UserSettings.Theme.BLACK
    return {
        "kathaa_settings": prefs,
        "theme": theme,
        "demo_mode": settings.DEMO_MODE,
        "max_upload_mb": settings.MAX_UPLOAD_MB,
        "steps": STEPS,
    }
