from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user with role-based access."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PROFESSOR = "professor", "Professor"
        ADMIN = "admin", "Administrator"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "first_name", "last_name"]

    class Meta:
        db_table = "users"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_professor(self):
        return self.role == self.Role.PROFESSOR

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN


class StudentProfile(models.Model):
    """Extended profile for students."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    student_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    year = models.PositiveIntegerField(default=1)
    gpa = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    group = models.ForeignKey(
        "academics.Group", on_delete=models.SET_NULL, null=True, blank=True, related_name="students"
    )

    class Meta:
        db_table = "student_profiles"

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.student_id}"


class ProfessorProfile(models.Model):
    """Extended profile for professors."""

    class Title(models.TextChoices):
        PROFESSOR = "professor", "Professor"
        ASSOCIATE = "associate", "Associate Professor"
        ASSISTANT = "assistant", "Assistant Professor"
        DOCTOR = "doctor", "Doctor"
        LECTURER = "lecturer", "Lecturer"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="professor_profile")
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    title = models.CharField(max_length=20, choices=Title.choices, default=Title.LECTURER)

    class Meta:
        db_table = "professor_profiles"

    def __str__(self):
        return f"{self.get_title_display()} {self.user.get_full_name()}"


class AdminProfile(models.Model):
    """Extended profile for administrators."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="admin_profile")
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    office = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = "admin_profiles"

    def __str__(self):
        return f"Admin: {self.user.get_full_name()}"
