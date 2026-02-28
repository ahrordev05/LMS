from django.contrib import admin
from .models import Assignment, Submission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "module", "max_score", "due_date", "submission_count")
    list_filter = ("module", "due_date")
    search_fields = ("title", "module__title", "module__code")
    date_hierarchy = "due_date"

    def submission_count(self, obj):
        return obj.submissions.count()
    submission_count.short_description = "Submissions"


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("student", "assignment", "status", "score", "submitted_at")
    list_filter = ("status", "assignment__module")
    search_fields = ("student__email", "assignment__title")
    date_hierarchy = "submitted_at"
