from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, StudentProfile, ProfessorProfile, AdminProfile


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data["email"], password=data["password"])
        if user is None:
            raise serializers.ValidationError("Invalid credentials.")
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled.")
        data["user"] = user
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    student_id = serializers.CharField(required=False)

    class Meta:
        model = User
        fields = ["email", "username", "first_name", "last_name", "password", "role", "student_id"]

    def create(self, validated_data):
        student_id = validated_data.pop("student_id", None)
        password = validated_data.pop("password")
        user = User.objects.create_user(**validated_data, password=password)

        # Auto-create profile
        if user.role == User.Role.STUDENT and student_id:
            StudentProfile.objects.create(user=user, student_id=student_id, department="Undeclared")

        return user


class StudentProfileSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source="group.name", read_only=True, default=None)

    class Meta:
        model = StudentProfile
        fields = ["student_id", "department", "year", "gpa", "group", "group_name"]
        read_only_fields = ["gpa"]


class ProfessorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfessorProfile
        fields = ["employee_id", "department", "title"]


class AdminProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminProfile
        fields = ["employee_id", "department", "office"]


class UserSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer(read_only=True)
    professor_profile = ProfessorProfileSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "email", "username", "first_name", "last_name", "full_name",
            "role", "phone", "avatar", "student_profile", "professor_profile",
            "date_joined",
        ]
        read_only_fields = ["id", "email", "role", "date_joined"]

    def get_full_name(self, obj):
        return obj.get_full_name()


class UserListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for lists."""
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role", "avatar"]

    def get_full_name(self, obj):
        return obj.get_full_name()
