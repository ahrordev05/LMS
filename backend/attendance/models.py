import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class AttendanceSession(models.Model):
    """A QR-based attendance session created by a professor."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module = models.ForeignKey("academics.Module", on_delete=models.CASCADE, related_name="attendance_sessions")
    schedule = models.ForeignKey(
        "academics.Schedule", on_delete=models.SET_NULL, null=True, blank=True, related_name="attendance_sessions"
    )
    professor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_sessions",
        limit_choices_to={"role": "professor"},
    )
    qr_code = models.CharField(max_length=255, unique=True)
    qr_image = models.ImageField(upload_to="qr_codes/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    radius_meters = models.PositiveIntegerField(default=200)  # GPS proximity radius
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "attendance_sessions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Session {self.id} - {self.module.code}"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def is_valid(self):
        return self.is_active and not self.is_expired


class AttendanceRecord(models.Model):
    """Individual attendance record when a student scans a QR."""

    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name="records")
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendance_records",
        limit_choices_to={"role": "student"},
    )
    scanned_at = models.DateTimeField(auto_now_add=True)
    is_valid = models.BooleanField(default=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    device_info = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "attendance_records"
        unique_together = ["session", "student"]  # Prevent duplicate scans
        ordering = ["-scanned_at"]

    def __str__(self):
        return f"{self.student.email} → {self.session.module.code} ({self.scanned_at})"
