from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"groups", views.GroupViewSet)
router.register(r"modules", views.ModuleViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("my-enrollments/", views.EnrolledModulesView.as_view(), name="my-enrollments"),
    path("my-schedule/", views.ScheduleView.as_view(), name="my-schedule"),
]
