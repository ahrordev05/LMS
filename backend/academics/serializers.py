from rest_framework import serializers
from .models import Group, Module, Enrollment, Schedule


class GroupSerializer(serializers.ModelSerializer):
    student_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Group
        fields = ["id", "name", "department", "year", "capacity", "student_count"]


class ScheduleSerializer(serializers.ModelSerializer):
    module_code = serializers.CharField(source="module.code", read_only=True)
    module_title = serializers.CharField(source="module.title", read_only=True)
    professor_name = serializers.SerializerMethodField()
    day_name = serializers.CharField(source="get_day_of_week_display", read_only=True)

    class Meta:
        model = Schedule
        fields = [
            "id", "module", "module_code", "module_title", "professor_name",
            "day_of_week", "day_name", "start_time", "end_time", "room", "building",
        ]

    def get_professor_name(self, obj):
        prof = obj.module.professor
        title = ""
        if hasattr(prof, "professor_profile"):
            title = prof.professor_profile.get_title_display() + " "
        return f"{title}{prof.get_full_name()}"


class ModuleSerializer(serializers.ModelSerializer):
    professor_name = serializers.SerializerMethodField()
    schedules = ScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = [
            "id", "code", "title", "description", "credits", "semester",
            "professor", "professor_name", "icon", "is_active", "schedules",
        ]

    def get_professor_name(self, obj):
        prof = obj.professor
        title = ""
        if hasattr(prof, "professor_profile"):
            title = prof.professor_profile.get_title_display() + " "
        return f"{title}{prof.get_full_name()}"


class ModuleListSerializer(serializers.ModelSerializer):
    """Lightweight module serializer for lists."""
    professor_name = serializers.SerializerMethodField()

    class Meta:
        model = Module
        fields = ["id", "code", "title", "credits", "semester", "professor_name", "icon", "is_active"]

    def get_professor_name(self, obj):
        return obj.professor.get_full_name()


class EnrollmentSerializer(serializers.ModelSerializer):
    module = ModuleListSerializer(read_only=True)
    module_id = serializers.PrimaryKeyRelatedField(
        queryset=Module.objects.all(), source="module", write_only=True
    )

    class Meta:
        model = Enrollment
        fields = ["id", "module", "module_id", "status", "progress", "final_grade", "enrolled_at"]
        read_only_fields = ["enrolled_at"]
