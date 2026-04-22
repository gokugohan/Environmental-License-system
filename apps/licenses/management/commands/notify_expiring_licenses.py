"""
Management command: notify_expiring_licenses

Sends email reminders to license holders whose IssuedLicense expires in
exactly 90, 30, or 7 days (configurable via --days).

Usage:
    python manage.py notify_expiring_licenses
    python manage.py notify_expiring_licenses --days 30 60 90
    python manage.py notify_expiring_licenses --dry-run

Schedule: run daily via cron / Task Scheduler.
"""
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.licenses.models import IssuedLicense
from apps.licenses.notifications import notify_expiring_license


class Command(BaseCommand):
    help = 'Send expiry reminder emails to license holders (run daily via cron).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            nargs='+',
            type=int,
            default=[90, 30, 7],
            metavar='N',
            help='Days-before-expiry to trigger a reminder (default: 90 30 7)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            default=False,
            help='Log which licenses would be notified without sending any email.',
        )

    def handle(self, *args, **options):
        today = timezone.now().date()
        dry_run = options['dry_run']
        notify_days = sorted(set(options['days']))

        self.stdout.write(
            self.style.MIGRATE_HEADING(
                f'Checking for licenses expiring in {notify_days} days '
                f'(dry_run={dry_run}) …'
            )
        )

        total_sent = 0

        for days in notify_days:
            target_date = today + timedelta(days=days)
            expiring = IssuedLicense.objects.filter(
                expiry_date=target_date,
                is_active=True,
            ).select_related('application__applicant', 'application__license_type')

            count = expiring.count()
            if count == 0:
                self.stdout.write(f'  [{days:>3}d]  No licenses expiring on {target_date}.')
                continue

            self.stdout.write(
                self.style.WARNING(
                    f'  [{days:>3}d]  {count} license(s) expiring on {target_date}:'
                )
            )

            for lic in expiring:
                app = lic.application
                email = app.contact_email or (
                    app.applicant.email if app.applicant else '(no email)'
                )
                self.stdout.write(
                    f'         – {lic.license_number}  →  {email}'
                )
                if not dry_run:
                    notify_expiring_license(lic, days_remaining=days)
                    total_sent += 1

        if dry_run:
            self.stdout.write(self.style.NOTICE('Dry run complete — no emails sent.'))
        else:
            self.stdout.write(
                self.style.SUCCESS(f'Done. {total_sent} reminder email(s) dispatched.')
            )
