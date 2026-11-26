from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from api import views
from marketplace.views import razorpay_webhook

urlpatterns = [
    path("auth/token/", TokenObtainPairView.as_view(), name="token-obtain"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("auth/me/", views.AuthMeView.as_view(), name="api-auth-me"),
    path("auth/delete/", views.DeleteDataView.as_view(), name="api-delete-data"),
    path("chapters/", views.ChapterListCreateView.as_view(), name="api-chapters"),
    path("chapters/<int:pk>/", views.ChapterDetailView.as_view(), name="api-chapter-detail"),
    path("sessions/", views.SessionListCreateView.as_view(), name="api-sessions"),
    path("sessions/<int:session_id>/", views.SessionDetailView.as_view(), name="api-session-detail"),
    path("sessions/<int:session_id>/advance/", views.AdvanceSessionView.as_view(), name="api-session-advance"),
    path("sessions/<int:session_id>/alignment/", views.AlignmentIngestView.as_view(), name="api-alignment"),
    path("sessions/<int:session_id>/quiz/", views.QuizView.as_view(), name="api-quiz"),
    path("sessions/<int:session_id>/score/", views.ScoreView.as_view(), name="api-score"),
    path("sessions/<int:session_id>/homework/", views.HomeworkView.as_view(), name="api-homework"),
    path("ledger/", views.LedgerView.as_view(), name="api-ledger"),
    path("revisions/", views.RevisionTaskView.as_view(), name="api-revisions"),
    path("marketplace/courses/", views.CourseListView.as_view(), name="api-courses"),
    path("marketplace/courses/<int:pk>/", views.CourseDetailView.as_view(), name="api-course-detail"),
    path("marketplace/purchase/intent/", views.PurchaseIntentView.as_view(), name="api-purchase-intent"),
    path("marketplace/purchase/<int:purchase_id>/verify/", views.PurchaseVerifyView.as_view(), name="api-purchase-verify"),
    path("marketplace/webhook/", razorpay_webhook, name="api-webhook"),
    path("studio/heatmap/<int:chapter_id>/", views.StudioHeatmapView.as_view(), name="api-heatmap"),
    path("studio/earnings/", views.StudioEarningsView.as_view(), name="api-earnings"),
    path("schema/", SpectacularAPIView.as_view(), name="api-schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="api-schema"), name="api-docs"),
]
