import os
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.licenses.models import LicenseApplication
from django.core.mail import send_mail
from django.conf import settings
from django.utils.translation import gettext as _

class Command(BaseCommand):
    help = 'Scans active applications for SLA deadlines and sends alerts'

    def handle(self, *args, **options):
        self.stdout.write('Scanning for SLA deadlines...')
        
        # Only track applications in active technical stages
        active_statuses = [
            'submitted', 'screening', 'public_consultation', 
            'under_review', 'inspection_scheduled', 'inspection_completed'
        ]
        
        applications = LicenseApplication.objects.filter(
            status__in=active_statuses,
            submitted_at__isnull=False
        ).select_related('license_type', 'assigned_reviewer')

        overdue_count = 0
        approaching_count = 0

        for app in applications:
            elapsed = app.sla_days_elapsed
            limit = app.license_type.processing_days
            
            if elapsed > limit:
                overdue_count += 1
                self.stdout.write(self.style.ERROR(f'OVERDUE: {app.application_number} ({elapsed}/{limit} days)'))
                # Logic to notify reviewer could go here
            elif elapsed > (limit * 0.8):
                approaching_count += 1
                self.stdout.write(self.style.WARNING(f'APPROACHING: {app.application_number} ({elapsed}/{limit} days)'))

        self.stdout.write(self.style.SUCCESS(
            f'\nScan complete: {overdue_count} overdue, {approaching_count} approaching deadline.'
        ))
