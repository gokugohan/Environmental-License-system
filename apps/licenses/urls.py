from django.urls import path
from . import views

app_name = 'licenses'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('staff/', views.staff_dashboard, name='staff_dashboard'),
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
    path('inspections/<int:inspection_pk>/report/', views.submit_inspection_report, name='inspection_report'),
    path('licenses/my/', views.my_licenses, name='my_licenses'),
    path('licenses/<int:pk>/', views.view_license, name='view_license'),
    # PDF exports
    path('licenses/<int:pk>/pdf/', views.download_license_pdf, name='license_pdf'),
    path('applications/<int:pk>/pdf/', views.download_application_pdf, name='application_pdf'),
    # GIS map
    path('map/', views.map_view, name='map'),
    path('map/data.json', views.applications_geojson, name='map_geojson'),
]
