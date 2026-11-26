from django.urls import path

from . import views

urlpatterns = [
    path("", views.StudioDashboardView.as_view(), name="studio-dashboard"),
    path("courses/", views.StudioCoursesView.as_view(), name="studio-courses"),
    path("courses/new/", views.CourseWizardView.as_view(), name="studio-course-new"),
    path("earnings/", views.EarningsView.as_view(), name="studio-earnings"),
]
