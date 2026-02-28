from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"sessions", views.AttendanceSessionViewSet, basename="attendance-session")

urlpatterns = [
    path("", include(router.urls)),
    path("scan/", views.scan_qr_view, name="scan-qr"),
    path("history/", views.attendance_history_view, name="attendance-history"),
    path("analytics/", views.analytics_view, name="analytics"),
]
