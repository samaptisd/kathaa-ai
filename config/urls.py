from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import include, path

from accounts.views import AuthView, SignUpView
from core import views as core_views

urlpatterns = [
    path("", core_views.landing, name="landing"),
    path("admin/", admin.site.urls),
    path("auth/", AuthView.as_view(), name="auth"),
    path("auth/signup/", SignUpView.as_view(), name="signup"),
    path("auth/logout/", LogoutView.as_view(next_page="/"), name="logout"),
    path("home/", core_views.home, name="home"),
    path("upload/", include("chapters.urls")),
    path("", include("classroom.urls")),
    path("market/", include("marketplace.urls")),
    path("settings/", core_views.SettingsView.as_view(), name="settings"),
    path("settings/theme/", core_views.set_theme, name="set-theme"),
    path("settings/delete-data/", core_views.delete_my_data, name="delete-data"),
    path("studio/", include("studio.urls")),
    path("api/v1/", include("api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
