from rest_framework import viewsets, generics
from rest_framework.decorators import api_view, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.permissions import IsStudent, IsProfessor, IsAdminUser
from .models import Group, Module, Enrollment, Schedule
from .serializers import (
    GroupSerializer, ModuleSerializer, ModuleListSerializer,
    EnrollmentSerializer, ScheduleSerializer,
)


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    """List and retrieve groups."""
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    filterset_fields = ["department", "year"]
    search_fields = ["name", "department"]

    @action(detail=True, methods=["get"])
    def members(self, request, pk=None):
        """List students in a group."""
        group = self.get_object()
        from users.serializers import UserListSerializer
        students = [sp.user for sp in group.students.select_related("user").all()]
        return Response(UserListSerializer(students, many=True).data)


class ModuleViewSet(viewsets.ModelViewSet):
    """CRUD for modules."""
    queryset = Module.objects.select_related("professor").prefetch_related("schedules").all()
    filterset_fields = ["semester", "is_active", "professor"]
    search_fields = ["code", "title"]

    def get_serializer_class(self):
        if self.action == "list":
            return ModuleListSerializer
        return ModuleSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), (IsProfessor() or IsAdminUser())]
        return [IsAuthenticated()]


class EnrolledModulesView(generics.ListAPIView):
    """List modules the current student is enrolled in."""
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Enrollment.objects.filter(
            student=self.request.user
        ).select_related("module", "module__professor")


class ScheduleView(generics.ListAPIView):
    """Get the schedule for the current user."""
    serializer_class = ScheduleSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["day_of_week"]

    def get_queryset(self):
        user = self.request.user
        if user.is_student:
            # Schedules for enrolled modules
            enrolled_modules = Enrollment.objects.filter(
                student=user, status="active"
            ).values_list("module_id", flat=True)
            return Schedule.objects.filter(
                module_id__in=enrolled_modules
            ).select_related("module", "module__professor")
        elif user.is_professor:
            return Schedule.objects.filter(
                module__professor=user
            ).select_related("module")
        return Schedule.objects.none()
