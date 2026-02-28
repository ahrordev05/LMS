from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    """Authenticate user and return JWT tokens."""
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.validated_data["user"]
    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    })


@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    """Register a new user."""
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    refresh = RefreshToken.for_user(user)

    return Response({
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": UserSerializer(user).data,
    }, status=status.HTTP_201_CREATED)


class ProfileView(generics.RetrieveUpdateAPIView):
    """Get/update the current user's profile."""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@api_view(["GET"])
def dashboard_view(request):
    """Aggregated dashboard data for the current user."""
    user = request.user

    data = {
        "user": UserSerializer(user).data,
    }

    if user.is_student:
        profile = getattr(user, "student_profile", None)
        enrollments = user.enrollments.filter(status="active")
        attendance_total = user.attendance_records.count()
        attendance_valid = user.attendance_records.filter(is_valid=True).count()

        data.update({
            "gpa": float(profile.gpa) if profile else 0.0,
            "attendance_rate": round(attendance_valid / attendance_total * 100, 1) if attendance_total > 0 else 0,
            "active_modules": enrollments.count(),
            "unread_notifications": user.notifications.filter(is_read=False).count(),
        })

    return Response(data)
