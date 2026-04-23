from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    LicenseCategory, LicenseType, LicenseApplication,
    ApplicationDocument, ApplicationReview, Inspection, IssuedLicense,
    EmailLog, ApplicantResponse, ApplicationAuditLog,
    # Phase 1 — Legally Critical
    ProjectScreening, PublicConsultation, PublicComment, EIATermsOfReference,
    # Phase 2 — Important
    EvaluationCommittee, CommitteeMember, FeeSchedule, Payment,
    StatusTransitionLog,
    # Phase 3 — Nice-to-Have
    LicenseAmendment,
)


@admin.register(LicenseCategory)
class LicenseCategoryAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'name_pt', 'name_tet', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    search_fields = ['code', 'name', 'name_pt', 'name_tet']
    list_filter = ['is_active']


class LicenseTypeInline(admin.TabularInline):
    model = LicenseType
    extra = 0
    fields = ['code', 'name', 'risk_level', 'fee_amount', 'processing_days', 'validity_years', 'is_active']


@admin.register(LicenseType)
class LicenseTypeAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'category', 'risk_level', 'fee_amount', 'processing_days', 'validity_years', 'is_active']
    list_filter = ['category', 'risk_level', 'is_active']
    search_fields = ['code', 'name', 'name_pt', 'name_tet']
    list_editable = ['fee_amount', 'is_active']


class ApplicationDocumentInline(admin.TabularInline):
    model = ApplicationDocument
    extra = 0
    readonly_fields = ['uploaded_by', 'uploaded_at']


class ApplicationReviewInline(admin.TabularInline):
    model = ApplicationReview
    extra = 0
    readonly_fields = ['reviewer', 'reviewed_at']


@admin.register(LicenseApplication)
class LicenseApplicationAdmin(admin.ModelAdmin):
    list_display = [
        'application_number', 'project_name', 'applicant',
        'license_type', 'municipality', 'status', 'submitted_at', 'created_at',
    ]
    list_filter = ['status', 'municipality', 'administrative_post', 'suku', 'license_type__category', 'license_type']
    search_fields = [
        'application_number', 'project_name', 'company_name',
        'applicant__first_name', 'applicant__last_name', 'applicant__email',
    ]
    readonly_fields = ['application_number', 'created_at', 'updated_at', 'submitted_at']
    inlines = [ApplicationDocumentInline, ApplicationReviewInline]
    date_hierarchy = 'created_at'
    list_select_related = ['applicant', 'license_type', 'assigned_reviewer']


@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ['application', 'inspector', 'scheduled_date', 'status', 'outcome']
    list_filter = ['status', 'outcome']
    search_fields = ['application__application_number', 'application__project_name']
    date_hierarchy = 'scheduled_date'
    list_select_related = ['application', 'inspector']


@admin.register(IssuedLicense)
class IssuedLicenseAdmin(admin.ModelAdmin):
    list_display = ['license_number', 'application', 'issued_date', 'expiry_date', 'is_active', 'verification_code']
    list_filter = ['is_active', 'issued_date']
    search_fields = ['license_number', 'verification_code', 'application__application_number', 'application__project_name']
    readonly_fields = ['license_number', 'verification_code']
    date_hierarchy = 'issued_date'
    list_select_related = ['application', 'issued_by']


@admin.register(EmailLog)
class EmailLogAdmin(admin.ModelAdmin):
    list_display = ['created_at', 'status', 'subject', 'recipients', 'template', 'sent_at']
    list_filter = ['status', 'template', 'created_at']
    search_fields = ['subject', 'recipients']
    readonly_fields = ['subject', 'recipients', 'template', 'status', 'error', 'created_at', 'sent_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']


@admin.register(ApplicantResponse)
class ApplicantResponseAdmin(admin.ModelAdmin):
    list_display = ['application', 'author', 'review', 'created_at']
    list_filter = ['created_at']
    search_fields = ['application__application_number', 'message']
    readonly_fields = ['application', 'review', 'author', 'message', 'created_at']
    list_select_related = ['application', 'author', 'review']


@admin.register(ApplicationAuditLog)
class ApplicationAuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'application', 'action', 'actor', 'old_status', 'new_status']
    list_filter = ['action', 'timestamp']
    search_fields = ['application__application_number', 'details']
    readonly_fields = ['application', 'action', 'actor', 'timestamp', 'details', 'old_status', 'new_status']
    date_hierarchy = 'timestamp'
    list_select_related = ['application', 'actor']
    ordering = ['-timestamp']


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — Legally Critical (Decree-Law 5/2011)
# ═══════════════════════════════════════════════════════════════════════════════

@admin.register(ProjectScreening)
class ProjectScreeningAdmin(admin.ModelAdmin):
    list_display = ['application', 'category', 'determination_date', 'determined_by', 'requires_full_eia', 'requires_public_consultation']
    list_filter = ['category', 'requires_full_eia', 'requires_public_consultation']
    search_fields = ['application__application_number', 'justification']
    readonly_fields = ['determination_date']
    list_select_related = ['application', 'determined_by']


class PublicCommentInline(admin.TabularInline):
    model = PublicComment
    extra = 0
    readonly_fields = ['commenter_name', 'submitted_at']


@admin.register(PublicConsultation)
class PublicConsultationAdmin(admin.ModelAdmin):
    list_display = ['notice_title', 'application', 'consultation_start_date', 'consultation_end_date', 'status']
    list_filter = ['status']
    search_fields = ['notice_title', 'application__application_number']
    date_hierarchy = 'consultation_start_date'
    inlines = [PublicCommentInline]
    list_select_related = ['application', 'created_by']


@admin.register(PublicComment)
class PublicCommentAdmin(admin.ModelAdmin):
    list_display = ['commenter_name', 'commenter_organization', 'consultation', 'submitted_at', 'responded_by']
    list_filter = ['submitted_at']
    search_fields = ['commenter_name', 'comment_text']
    readonly_fields = ['submitted_at']


@admin.register(EIATermsOfReference)
class EIATermsOfReferenceAdmin(admin.ModelAdmin):
    list_display = ['application', 'issued_by', 'issued_date', 'submission_deadline']
    search_fields = ['application__application_number']
    readonly_fields = ['issued_date']
    list_select_related = ['application', 'issued_by']


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — Important Enhancements
# ═══════════════════════════════════════════════════════════════════════════════

class CommitteeMemberInline(admin.TabularInline):
    model = CommitteeMember
    extra = 1


@admin.register(EvaluationCommittee)
class EvaluationCommitteeAdmin(admin.ModelAdmin):
    list_display = ['application', 'formed_date', 'recommendation', 'recommendation_date']
    list_filter = ['recommendation']
    search_fields = ['application__application_number']
    inlines = [CommitteeMemberInline]
    list_select_related = ['application']


@admin.register(FeeSchedule)
class FeeScheduleAdmin(admin.ModelAdmin):
    list_display = ['license_type', 'stage', 'amount', 'is_active']
    list_filter = ['stage', 'is_active', 'license_type__category']
    list_editable = ['amount', 'is_active']
    list_select_related = ['license_type']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'application', 'amount', 'payment_method', 'payment_date', 'status', 'verified_by']
    list_filter = ['status', 'payment_method', 'payment_date']
    search_fields = ['receipt_number', 'reference_number', 'application__application_number']
    readonly_fields = ['receipt_number', 'created_at']
    date_hierarchy = 'payment_date'
    list_select_related = ['application', 'verified_by']


@admin.register(StatusTransitionLog)
class StatusTransitionLogAdmin(admin.ModelAdmin):
    list_display = ['application', 'status', 'entered_at', 'exited_at', 'duration_hours']
    list_filter = ['status']
    search_fields = ['application__application_number']
    readonly_fields = ['application', 'status', 'entered_at', 'exited_at', 'duration_hours']
    list_select_related = ['application']


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3 — Nice-to-Have
# ═══════════════════════════════════════════════════════════════════════════════

@admin.register(LicenseAmendment)
class LicenseAmendmentAdmin(admin.ModelAdmin):
    list_display = ['license', 'amendment_type', 'status', 'requested_by', 'requested_at', 'decision_date']
    list_filter = ['amendment_type', 'status']
    search_fields = ['license__license_number', 'description']
    readonly_fields = ['requested_at']
    list_select_related = ['license', 'requested_by', 'reviewed_by']
