from django.db import models
from django.conf import settings


class Ranking(models.Model):
    """Calculated student rankings, updated periodically."""

    class RankType(models.TextChoices):
        GPA = "gpa", "GPA"
        ATTENDANCE = "attendance", "Attendance"
        OVERALL = "overall", "Overall"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rankings",
        limit_choices_to={"role": "student"},
    )
    rank_type = models.CharField(max_length=20, choices=RankType.choices)
    rank = models.PositiveIntegerField()
    score = models.DecimalField(max_digits=5, decimal_places=2)
    total_students = models.PositiveIntegerField()
    department = models.CharField(max_length=100, blank=True)
    semester = models.CharField(max_length=20, blank=True)
    calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "rankings"
        ordering = ["rank"]
        unique_together = ["student", "rank_type", "semester"]

    def __str__(self):
        return f"#{self.rank} {self.student.email} ({self.rank_type})"
