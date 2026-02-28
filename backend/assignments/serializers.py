from rest_framework import serializers
from .models import Assignment, Submission


class AssignmentSerializer(serializers.ModelSerializer):
    module_code = serializers.CharField(source="module.code", read_only=True)
    submissions_count = serializers.SerializerMethodField()

    class Meta:
        model = Assignment
        fields = [
            "id", "module", "module_code", "title", "description",
            "due_date", "max_score", "weight", "file",
            "is_published", "created_at", "submissions_count",
        ]

    def get_submissions_count(self, obj):
        return obj.submissions.count()


class SubmissionSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.get_full_name", read_only=True)
    assignment_title = serializers.CharField(source="assignment.title", read_only=True)

    class Meta:
        model = Submission
        fields = [
            "id", "assignment", "assignment_title", "student", "student_name",
            "file", "comment", "submitted_at", "status", "score",
            "feedback", "graded_at",
        ]
        read_only_fields = ["id", "submitted_at", "student"]
