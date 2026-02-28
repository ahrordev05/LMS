from rest_framework import serializers
from .models import Ranking
from users.serializers import UserListSerializer


class RankingSerializer(serializers.ModelSerializer):
    student_info = UserListSerializer(source="student", read_only=True)
    department = serializers.SerializerMethodField()

    class Meta:
        model = Ranking
        fields = [
            "id", "student", "student_info", "rank_type", "rank",
            "score", "total_students", "department", "semester", "calculated_at",
        ]

    def get_department(self, obj):
        if obj.department:
            return obj.department
        profile = getattr(obj.student, "student_profile", None)
        return profile.department if profile else ""
