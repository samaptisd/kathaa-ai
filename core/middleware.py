from django.conf import settings

from accounts.models import UserSettings


class UserPreferencesMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.kathaa_settings = None
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            try:
                prefs, _ = UserSettings.objects.get_or_create(user=user)
                request.kathaa_settings = prefs
                if prefs.ui_language and prefs.ui_language != settings.LANGUAGE_CODE:
                    from django.utils import translation

                    translation.activate(prefs.ui_language)
            except Exception:
                request.kathaa_settings = None
        return self.get_response(request)
