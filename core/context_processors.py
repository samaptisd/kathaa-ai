from django.conf import settings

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
    return {
        "kathaa_settings": get_user_settings(request.user),
        "demo_mode": settings.DEMO_MODE,
        "max_upload_mb": settings.MAX_UPLOAD_MB,
        "steps": STEPS,
    }
