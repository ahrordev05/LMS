from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"", views.NotificationViewSet, basename="notification")

urlpatterns = [
    path("unread-count/", views.unread_count_view, name="unread-count"),
    path("", include(router.urls)),
]
