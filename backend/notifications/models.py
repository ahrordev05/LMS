from django.db import models
from django.conf import settings


class Notification(models.Model):
    """User notifications."""

    class NotifType(models.TextChoices):
        ANNOUNCEMENT = "announcement", "Announcement"
        ASSIGNMENT = "assignment", "Assignment"
        GRADE = "grade", "Grade"
        ATTENDANCE = "attendance", "Attendance"
        FORM = "form", "Form Update"
        SYSTEM = "system", "System"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    notif_type = models.CharField(max_length=20, choices=NotifType.choices, default=NotifType.SYSTEM)
    title = models.CharField(max_length=200)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    data = models.JSONField(default=dict, blank=True)  # Extra data (e.g., link target)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} → {self.recipient.email}"
