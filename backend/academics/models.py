from django.db import models
from django.conf import settings


class Group(models.Model):
    """Academic group (e.g., CS-22)."""

    name = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    capacity = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "groups"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.department}"

    @property
    def student_count(self):
        return self.students.count()


class Module(models.Model):
    """Academic module / course."""

    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.PositiveIntegerField(default=3)
    semester = models.CharField(max_length=20)  # e.g., "Spring 2024"
    professor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="taught_modules",
        limit_choices_to={"role": "professor"},
    )
    icon = models.CharField(max_length=50, blank=True, default="menu_book")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "modules"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code}: {self.title}"


class Enrollment(models.Model):
    """Student enrollment in a module."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
        DROPPED = "dropped", "Dropped"
        UPCOMING = "upcoming", "Upcoming"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments",
        limit_choices_to={"role": "student"},
    )
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="enrollments")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    progress = models.FloatField(default=0.0)  # 0.0 to 1.0
    final_grade = models.CharField(max_length=5, blank=True)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "enrollments"
        unique_together = ["student", "module"]

    def __str__(self):
        return f"{self.student.email} → {self.module.code}"


class Schedule(models.Model):
    """Weekly schedule entries."""

    class DayOfWeek(models.IntegerChoices):
        MONDAY = 0, "Monday"
        TUESDAY = 1, "Tuesday"
        WEDNESDAY = 2, "Wednesday"
        THURSDAY = 3, "Thursday"
        FRIDAY = 4, "Friday"
        SATURDAY = 5, "Saturday"

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="schedules")
    day_of_week = models.IntegerField(choices=DayOfWeek.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=50)
    building = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = "schedules"
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return f"{self.module.code} - {self.get_day_of_week_display()} {self.start_time}"
