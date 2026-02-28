from django.contrib import admin
from .models import Group, Module, Enrollment, Schedule


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "year", "student_count")
    list_filter = ("department", "year")
    search_fields = ("name", "department")

    def student_count(self, obj):
        return obj.students.count()
    student_count.short_description = "Students"


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "professor", "credits", "semester", "enrollment_count")
    list_filter = ("semester", "credits", "professor")
    search_fields = ("code", "title", "professor__email")

    def enrollment_count(self, obj):
        return obj.enrollments.filter(status="active").count()
    enrollment_count.short_description = "Enrolled"


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "module", "status", "enrolled_at", "progress")
    list_filter = ("status", "module")
    search_fields = ("student__email", "module__title")
    date_hierarchy = "enrolled_at"


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("module", "day_of_week", "start_time", "end_time", "room", "building")
    list_filter = ("day_of_week", "building", "module")
    search_fields = ("module__title", "room", "building")
