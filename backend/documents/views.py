from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.permissions import IsStudent, IsAdminUser
from .models import Certificate, AcademicForm
from .serializers import CertificateSerializer, AcademicFormSerializer


class CertificateViewSet(viewsets.ModelViewSet):
    """Students request certificates, system generates PDFs."""
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["cert_type", "status"]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_user:
            return Certificate.objects.all()
        return Certificate.objects.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user, status="pending")

    @action(detail=True, methods=["post"])
    def generate(self, request, pk=None):
        """Trigger PDF generation for a certificate."""
        cert = self.get_object()
        if cert.status not in ("pending", "failed"):
            return Response(
                {"error": "Certificate cannot be regenerated in its current state."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cert.status = "generating"
        cert.save()

        # PDF generation would happen here (async in production)
        from .pdf_generator import generate_certificate_pdf
        try:
            generate_certificate_pdf(cert)
            cert.status = "ready"
            cert.generated_at = timezone.now()
            cert.save()
            return Response(CertificateSerializer(cert).data)
        except Exception as e:
            cert.status = "failed"
            cert.notes = str(e)
            cert.save()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AcademicFormViewSet(viewsets.ModelViewSet):
    """Students create forms, admins review/approve."""
    serializer_class = AcademicFormSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["form_type", "status"]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin_user:
            return AcademicForm.objects.all()
        return AcademicForm.objects.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        """Submit a draft form for review."""
        form = self.get_object()
        if form.status != "draft":
            return Response({"error": "Only draft forms can be submitted."}, status=status.HTTP_400_BAD_REQUEST)
        form.status = "submitted"
        form.submitted_at = timezone.now()
        form.save()
        return Response(AcademicFormSerializer(form).data)

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        """Admin reviews a form (approve/reject)."""
        if not request.user.is_admin_user:
            return Response({"error": "Only admins can review forms."}, status=status.HTTP_403_FORBIDDEN)

        form = self.get_object()
        decision = request.data.get("decision")  # "approved" or "rejected"
        notes = request.data.get("notes", "")

        if decision not in ("approved", "rejected"):
            return Response({"error": "Decision must be 'approved' or 'rejected'."}, status=status.HTTP_400_BAD_REQUEST)

        form.status = decision
        form.reviewer = request.user
        form.reviewer_notes = notes
        form.reviewed_at = timezone.now()
        form.save()
        return Response(AcademicFormSerializer(form).data)
