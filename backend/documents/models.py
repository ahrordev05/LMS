from django.db import models
from django.conf import settings


class Certificate(models.Model):
    """Academic certificates and documents."""

    class CertType(models.TextChoices):
        ADMISSION = "admission", "Certificate of Admission"
        STUDY = "study", "Certificate of Study"
        EMBASSY = "embassy", "Embassy Certificate"
        MILITARY = "military", "Military Office Certificate"
        TRANSCRIPT = "transcript", "Academic Transcript"
        DEANS_LIST = "deans_list", "Dean's List Certificate"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        GENERATING = "generating", "Generating"
        READY = "ready", "Ready"
        DOWNLOADED = "downloaded", "Downloaded"
        FAILED = "failed", "Failed"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="certificates",
        limit_choices_to={"role": "student"},
    )
    cert_type = models.CharField(max_length=20, choices=CertType.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    file = models.FileField(upload_to="certificates/", blank=True, null=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)  # bytes
    requested_at = models.DateTimeField(auto_now_add=True)
    generated_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "certificates"
        ordering = ["-requested_at"]

    def __str__(self):
        return f"{self.get_cert_type_display()} - {self.student.email}"


class AcademicForm(models.Model):
    """Academic request forms with approval workflow."""

    class FormType(models.TextChoices):
        INTERNAL_TRANSFER = "internal_transfer", "Internal Transfer"
        WITHDRAWAL = "withdrawal", "Withdrawal"
        ACADEMIC_LEAVE = "academic_leave", "Academic Leave"
        COURSE_ADD = "course_add", "Course Add/Drop"
        GRADE_APPEAL = "grade_appeal", "Grade Appeal"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        ARCHIVED = "archived", "Archived"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="academic_forms",
        limit_choices_to={"role": "student"},
    )
    form_type = models.CharField(max_length=20, choices=FormType.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    data = models.JSONField(default=dict)  # Flexible form data
    reason = models.TextField(blank=True)
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_forms",
    )
    reviewer_notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "academic_forms"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_form_type_display()} - {self.student.email} ({self.status})"
