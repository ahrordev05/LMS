from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "student"


class IsProfessor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "professor"


class IsAdminUser(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "admin"


class IsStudentOrProfessor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ("student", "professor")


class IsOwnerOrAdmin(BasePermission):
    """Object-level permission: user is the owner or an admin."""

    def has_object_permission(self, request, view, obj):
        if request.user.role == "admin":
            return True
        # Try common owner field names
        for field in ("user", "student", "recipient"):
            if hasattr(obj, field) and getattr(obj, field) == request.user:
                return True
        return False
