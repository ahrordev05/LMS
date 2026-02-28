from django.contrib import admin
from .models import AttendanceSession, AttendanceRecord


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ("module", "professor", "created_at", "expires_at", "is_active", "record_count")
    list_filter = ("is_active", "module", "professor")
    search_fields = ("module__title", "module__code", "professor__email")
    readonly_fields = ("qr_code", "qr_image", "created_at")
    date_hierarchy = "created_at"

    def record_count(self, obj):
        return obj.records.filter(is_valid=True).count()
    record_count.short_description = "Present"


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ("student", "session_module", "scanned_at", "is_valid", "device_info")
    list_filter = ("is_valid", "session__module")
    search_fields = ("student__email", "student__first_name", "student__last_name")
    date_hierarchy = "scanned_at"

    def session_module(self, obj):
        return obj.session.module.code
    session_module.short_description = "Module"
