from django.urls import path
from . import views

app_name = 'licenses'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('search/', views.global_search, name='global_search'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/analytics/', views.analytics_dashboard, name='analytics'),
    path('apply/', views.apply, name='apply'),
    path('applications/', views.application_list, name='application_list'),
    path('applications/<int:pk>/', views.application_detail, name='application_detail'),
    path('applications/<int:pk>/edit/', views.application_edit, name='application_edit'),
    path('applications/<int:pk>/submit/', views.submit_application, name='submit_application'),
    path('applications/<int:pk>/review/', views.staff_review, name='staff_review'),
    path('applications/<int:pk>/schedule-inspection/', views.schedule_inspection, name='schedule_inspection'),
    path('inspections/<int:inspection_pk>/reschedule/', views.reschedule_inspection, name='reschedule_inspection'),
    path('applications/<int:pk>/issue-license/', views.issue_license, name='issue_license'),
    path('applications/<int:pk>/documents/<int:doc_pk>/delete/', views.delete_document, name='delete_document'),
    path('applications/<int:pk>/respond/<int:review_pk>/', views.respond_to_review, name='respond_to_review'),
    path('applications/<int:pk>/resubmit/', views.resubmit_application, name='resubmit_application'),
    path('inspections/<int:inspection_pk>/report/', views.submit_inspection_report, name='inspection_report'),
    path('licenses/my/', views.my_licenses, name='my_licenses'),
    path('licenses/<int:pk>/', views.view_license, name='view_license'),
    path('licenses/<int:pk>/revoke/', views.revoke_license, name='revoke_license'),
    path('licenses/<int:pk>/renew/', views.renew_license, name='renew_license'),
    path('documents/my/', views.my_documents, name='my_documents'),
    # PDF exports
    path('licenses/<int:pk>/pdf/', views.download_license_pdf, name='license_pdf'),
    path('applications/<int:pk>/pdf/', views.download_application_pdf, name='application_pdf'),
    # GIS map
    path('map/', views.map_view, name='map'),
    path('map/data.json', views.applications_geojson, name='map_geojson'),
    # License Number Format Templates (admin)
    path('admin/number-formats/', views.license_number_formats, name='license_number_formats'),
    path('admin/number-formats/new/', views.save_license_number_format, name='license_number_format_new'),
    path('admin/number-formats/<int:pk>/edit/', views.save_license_number_format, name='license_number_format_edit'),
    path('admin/number-formats/preview/', views.preview_license_number_format, name='license_number_format_preview'),

    # ── Phase 1: Screening & EIA ──────────────────────────────────────────────
    path('applications/<int:pk>/screening/', views.project_screening, name='project_screening'),
    path('applications/<int:pk>/eia-tor/', views.issue_eia_tor, name='issue_eia_tor'),

    # ── Phase 1: Public Consultation ──────────────────────────────────────────
    path('applications/<int:pk>/consultation/create/', views.create_consultation, name='create_consultation'),
    path('consultations/', views.public_consultation_list, name='public_consultation_list'),
    path('consultations/<int:pk>/', views.public_consultation_detail, name='public_consultation_detail'),

    # ── Phase 2: Payments ─────────────────────────────────────────────────────
    path('applications/<int:pk>/payment/', views.record_payment, name='record_payment'),
    path('payments/<int:pk>/verify/', views.verify_payment, name='verify_payment'),

    # ── Phase 3: Public License Verification ──────────────────────────────────
    path('verify/', views.verify_license, name='verify_license'),
]
