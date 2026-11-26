from django.urls import path

from . import views

urlpatterns = [
    path("class/<int:session_id>/read/", views.ReadView.as_view(), name="classroom-read"),
    path("class/<int:session_id>/explain/", views.ExplainView.as_view(), name="classroom-explain"),
    path("class/<int:session_id>/quiz/", views.QuizView.as_view(), name="classroom-quiz"),
    path("class/<int:session_id>/recall/", views.RecallView.as_view(), name="classroom-recall"),
    path("class/<int:session_id>/homework/", views.HomeworkView.as_view(), name="classroom-homework"),
    path("class/<int:session_id>/test/", views.TestView.as_view(), name="classroom-test"),
    path("revise/", views.ReviseView.as_view(), name="revise"),
]
