from rest_framework import serializers
from .models import AttendanceSession, AttendanceRecord


class AttendanceSessionSerializer(serializers.ModelSerializer):
    module_code = serializers.CharField(source="module.code", read_only=True)
    module_title = serializers.CharField(source="module.title", read_only=True)
    is_valid = serializers.BooleanField(read_only=True)
    records_count = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceSession
        fields = [
            "id", "module", "module_code", "module_title", "schedule",
            "qr_code", "qr_image", "created_at", "expires_at",
            "latitude", "longitude", "radius_meters", "is_active",
            "is_valid", "records_count",
        ]
        read_only_fields = ["id", "qr_code", "qr_image", "created_at", "professor"]

    def get_records_count(self, obj):
        return obj.records.filter(is_valid=True).count()


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.get_full_name", read_only=True)
    module_code = serializers.CharField(source="session.module.code", read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = [
            "id", "session", "student", "student_name", "module_code",
            "scanned_at", "is_valid", "latitude", "longitude", "device_info",
        ]
        read_only_fields = ["id", "scanned_at", "student"]


class ScanQRSerializer(serializers.Serializer):
    """Serializer for QR scan requests."""
    qr_code = serializers.CharField()
    latitude = serializers.FloatField(required=False)
    longitude = serializers.FloatField(required=False)
    device_info = serializers.CharField(required=False, default="")
