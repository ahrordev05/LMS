from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsProfessor, IsStudent
from .models import Assignment, Submission
from .serializers import AssignmentSerializer, SubmissionSerializer


class AssignmentViewSet(viewsets.ModelViewSet):
    """CRUD for assignments. Professors create, students read."""
    serializer_class = AssignmentSerializer
    filterset_fields = ["module", "is_published"]
    search_fields = ["title"]

    def get_queryset(self):
        user = self.request.user
        if user.is_professor:
            return Assignment.objects.filter(module__professor=user)
        elif user.is_student:
            from academics.models import Enrollment
            enrolled = Enrollment.objects.filter(
                student=user, status="active"
            ).values_list("module_id", flat=True)
            return Assignment.objects.filter(module_id__in=enrolled, is_published=True)
        return Assignment.objects.none()

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsProfessor()]
        return [IsAuthenticated()]


class SubmissionViewSet(viewsets.ModelViewSet):
    """Students submit, professors grade."""
    serializer_class = SubmissionSerializer
    filterset_fields = ["assignment", "status"]

    def get_queryset(self):
        user = self.request.user
        if user.is_student:
            return Submission.objects.filter(student=user)
        elif user.is_professor:
            return Submission.objects.filter(assignment__module__professor=user)
        return Submission.objects.none()

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class MySubmissionsView(generics.ListAPIView):
    """List all submissions for the current student."""
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Submission.objects.filter(
            student=self.request.user
        ).select_related("assignment", "assignment__module")
