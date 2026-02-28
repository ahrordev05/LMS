import uuid
import math
import base64
from io import BytesIO
from django.core.files.base import ContentFile
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import qrcode

from users.permissions import IsProfessor, IsStudent
from .models import AttendanceSession, AttendanceRecord
from .serializers import (
    AttendanceSessionSerializer, AttendanceRecordSerializer, ScanQRSerializer,
)


class AttendanceSessionViewSet(viewsets.ModelViewSet):
    """Professors create/manage attendance sessions."""
    serializer_class = AttendanceSessionSerializer
    permission_classes = [IsAuthenticated, IsProfessor]

    def get_queryset(self):
        return AttendanceSession.objects.filter(
            professor=self.request.user
        ).select_related("module")

    def create(self, request, *args, **kwargs):
        """Generate a unique QR code and save the session, returning base64 QR image."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        qr_value = f"lms-att-{uuid.uuid4().hex[:16]}"

        # Generate QR image
        qr = qrcode.make(qr_value, box_size=10, border=2)
        buffer = BytesIO()
        qr.save(buffer, format="PNG")
        qr_bytes = buffer.getvalue()
        qr_image_file = ContentFile(qr_bytes, name=f"{qr_value}.png")
        qr_base64 = base64.b64encode(qr_bytes).decode("utf-8")

        expires_in = request.data.get("expires_in_minutes", 15)
        try:
            expires_in = int(expires_in)
        except (TypeError, ValueError):
            expires_in = 15
        expires_at = timezone.now() + timezone.timedelta(minutes=expires_in)

        session = serializer.save(
            professor=request.user,
            qr_code=qr_value,
            qr_image=qr_image_file,
            expires_at=expires_at,
        )

        response_data = AttendanceSessionSerializer(session).data
        response_data["qr_image"] = qr_base64
        response_data["qr_value"] = qr_value

        return Response(response_data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def mark_manual(self, request, pk=None):
        """Professor manually marks a student present/absent for a session."""
        session = self.get_object()
        student_id = request.data.get("student_id")
        is_present = request.data.get("is_present", True)

        if not student_id:
            return Response({"error": "student_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.auth import get_user_model
        User = get_user_model()
        try:
            student = User.objects.get(id=student_id, role="student")
        except User.DoesNotExist:
            return Response({"error": "Student not found."}, status=status.HTTP_404_NOT_FOUND)

        record, created = AttendanceRecord.objects.update_or_create(
            session=session,
            student=student,
            defaults={
                "is_valid": is_present,
                "device_info": "manual_by_professor",
            }
        )

        return Response({
            "message": f"{'Present' if is_present else 'Absent'} marked for {student.get_full_name()}",
            "record": AttendanceRecordSerializer(record).data,
            "created": created,
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def mark_bulk(self, request, pk=None):
        """Professor marks multiple students at once."""
        session = self.get_object()
        students_data = request.data.get("students", [])

        if not students_data:
            return Response({"error": "students list required."}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.auth import get_user_model
        User = get_user_model()
        results = []

        for entry in students_data:
            student_id = entry.get("student_id")
            is_present = entry.get("is_present", True)

            try:
                student = User.objects.get(id=student_id, role="student")
                record, created = AttendanceRecord.objects.update_or_create(
                    session=session,
                    student=student,
                    defaults={
                        "is_valid": is_present,
                        "device_info": "manual_bulk_by_professor",
                    }
                )
                results.append({
                    "student_id": student_id,
                    "name": student.get_full_name(),
                    "status": "present" if is_present else "absent",
                    "success": True,
                })
            except User.DoesNotExist:
                results.append({"student_id": student_id, "success": False, "error": "Not found"})

        return Response({"results": results, "total": len(results)})

    @action(detail=True, methods=["get"])
    def students(self, request, pk=None):
        """Get list of enrolled students for this session's module with their attendance status."""
        session = self.get_object()
        from academics.models import Enrollment
        from django.contrib.auth import get_user_model

        enrollments = Enrollment.objects.filter(
            module=session.module, status="active"
        ).select_related("student", "student__student_profile")

        existing_records = {
            r.student_id: r for r in session.records.all()
        }

        students = []
        for e in enrollments:
            record = existing_records.get(e.student_id)
            students.append({
                "id": e.student.id,
                "name": e.student.get_full_name(),
                "email": e.student.email,
                "student_id": getattr(e.student.student_profile, 'student_id', '') if hasattr(e.student, 'student_profile') else '',
                "is_present": record.is_valid if record else False,
                "has_record": record is not None,
                "scanned_at": record.scanned_at.isoformat() if record else None,
            })

        return Response({
            "session_id": str(session.id),
            "module": session.module.title,
            "students": students,
            "total": len(students),
            "present": sum(1 for s in students if s["is_present"]),
        })


@api_view(["POST"])
def scan_qr_view(request):
    """Student scans a QR code to mark attendance."""
    if not request.user.is_authenticated:
        return Response({"error": "Authentication required."}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = ScanQRSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    qr_code = serializer.validated_data["qr_code"]
    student_lat = serializer.validated_data.get("latitude")
    student_lng = serializer.validated_data.get("longitude")
    device_info = serializer.validated_data.get("device_info", "")

    try:
        session = AttendanceSession.objects.get(qr_code=qr_code)
    except AttendanceSession.DoesNotExist:
        return Response({"error": "Invalid QR code."}, status=status.HTTP_404_NOT_FOUND)

    if not session.is_valid:
        return Response(
            {"error": "This attendance session has expired or is closed."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if AttendanceRecord.objects.filter(session=session, student=request.user).exists():
        return Response(
            {"error": "You have already scanned for this session."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    is_in_range = True
    if session.latitude and session.longitude and student_lat and student_lng:
        distance = _haversine(session.latitude, session.longitude, student_lat, student_lng)
        is_in_range = distance <= session.radius_meters

    record = AttendanceRecord.objects.create(
        session=session,
        student=request.user,
        is_valid=is_in_range,
        latitude=student_lat,
        longitude=student_lng,
        device_info=device_info,
    )

    return Response({
        "message": "Attendance recorded successfully!" if is_in_range else "Attendance recorded, but out of range.",
        "record": AttendanceRecordSerializer(record).data,
        "in_range": is_in_range,
        "module": session.module.title,
    }, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def attendance_history_view(request):
    """Get attendance history for current user (student or professor)."""
    if not request.user.is_authenticated:
        return Response({"error": "Authentication required."}, status=status.HTTP_401_UNAUTHORIZED)

    if request.user.role == "professor":
        # Professor sees sessions they created
        sessions = AttendanceSession.objects.filter(
            professor=request.user
        ).select_related("module").order_by("-created_at")

        module_id = request.query_params.get("module")
        if module_id:
            sessions = sessions.filter(module_id=module_id)

        result = []
        for s in sessions[:50]:
            result.append({
                "session_id": str(s.id),
                "module_code": s.module.code,
                "module_title": s.module.title,
                "created_at": s.created_at.isoformat(),
                "expires_at": s.expires_at.isoformat(),
                "is_active": s.is_valid,
                "total_present": s.records.filter(is_valid=True).count(),
                "total_absent": s.records.filter(is_valid=False).count(),
            })
        return Response(result)
    else:
        # Student sees their attendance records
        records = AttendanceRecord.objects.filter(
            student=request.user
        ).select_related("session", "session__module").order_by("-scanned_at")

        module_id = request.query_params.get("module")
        if module_id:
            records = records.filter(session__module_id=module_id)

        serializer = AttendanceRecordSerializer(records[:100], many=True)
        return Response(serializer.data)


@api_view(["GET"])
def analytics_view(request):
    """Analytics endpoint: attendance rates, grade distributions, etc."""
    if not request.user.is_authenticated:
        return Response({"error": "Authentication required."}, status=status.HTTP_401_UNAUTHORIZED)

    from academics.models import Module, Enrollment
    from assignments.models import Assignment, Submission
    from django.contrib.auth import get_user_model
    from django.db.models import Count, Avg
    User = get_user_model()

    # Total counts
    total_students = User.objects.filter(role="student").count()
    total_professors = User.objects.filter(role="professor").count()
    total_modules = Module.objects.count()
    total_sessions = AttendanceSession.objects.count()

    # Attendance rate
    total_records = AttendanceRecord.objects.count()
    valid_records = AttendanceRecord.objects.filter(is_valid=True).count()
    attendance_rate = (valid_records / total_records * 100) if total_records > 0 else 0

    # Module stats
    module_stats = []
    for mod in Module.objects.all()[:10]:
        enrolled = Enrollment.objects.filter(module=mod, status="active").count()
        sessions = mod.attendance_sessions.count()
        assignments = Assignment.objects.filter(module=mod).count()
        module_stats.append({
            "id": mod.id,
            "code": mod.code,
            "title": mod.title,
            "enrolled": enrolled,
            "sessions": sessions,
            "assignments": assignments,
        })

    # Grade distribution
    submissions = Submission.objects.filter(score__isnull=False)
    avg_score = submissions.aggregate(avg=Avg("score"))["avg"] or 0

    return Response({
        "overview": {
            "total_students": total_students,
            "total_professors": total_professors,
            "total_modules": total_modules,
            "total_sessions": total_sessions,
            "attendance_rate": round(attendance_rate, 1),
            "average_score": round(float(avg_score), 1),
        },
        "modules": module_stats,
    })


def _haversine(lat1, lng1, lat2, lng2):
    """Calculate distance in meters between two GPS coordinates."""
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
