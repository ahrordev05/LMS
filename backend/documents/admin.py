from django.contrib import admin
from .models import Certificate, AcademicForm


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("student", "cert_type", "status", "requested_at", "generated_at")
    list_filter = ("cert_type", "status")
    search_fields = ("student__email", "student__first_name", "student__last_name")
    date_hierarchy = "requested_at"
    actions = ["mark_ready"]

    def mark_ready(self, request, queryset):
        queryset.update(status="ready")
    mark_ready.short_description = "Mark selected as Ready"


@admin.register(AcademicForm)
class AcademicFormAdmin(admin.ModelAdmin):
    list_display = ("student", "form_type", "status", "submitted_at", "reviewer", "reviewed_at")
    list_filter = ("form_type", "status")
    search_fields = ("student__email", "reason")
    date_hierarchy = "created_at"
    actions = ["approve_forms", "reject_forms"]

    def approve_forms(self, request, queryset):
        from django.utils import timezone
        queryset.update(status="approved", reviewer=request.user, reviewed_at=timezone.now())
    approve_forms.short_description = "Approve selected forms"

    def reject_forms(self, request, queryset):
        from django.utils import timezone
        queryset.update(status="rejected", reviewer=request.user, reviewed_at=timezone.now())
    reject_forms.short_description = "Reject selected forms"
