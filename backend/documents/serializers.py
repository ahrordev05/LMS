from rest_framework import serializers
from .models import Certificate, AcademicForm


class CertificateSerializer(serializers.ModelSerializer):
    cert_type_display = serializers.CharField(source="get_cert_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Certificate
        fields = [
            "id", "cert_type", "cert_type_display", "status", "status_display",
            "file", "file_size", "requested_at", "generated_at", "notes",
        ]
        read_only_fields = ["id", "status", "file", "file_size", "requested_at", "generated_at"]


class AcademicFormSerializer(serializers.ModelSerializer):
    form_type_display = serializers.CharField(source="get_form_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    reviewer_name = serializers.SerializerMethodField()

    class Meta:
        model = AcademicForm
        fields = [
            "id", "form_type", "form_type_display", "status", "status_display",
            "data", "reason", "reviewer_name", "reviewer_notes",
            "submitted_at", "reviewed_at", "created_at",
        ]
        read_only_fields = [
            "id", "status", "reviewer_name", "reviewer_notes",
            "submitted_at", "reviewed_at", "created_at",
        ]

    def get_reviewer_name(self, obj):
        return obj.reviewer.get_full_name() if obj.reviewer else None
