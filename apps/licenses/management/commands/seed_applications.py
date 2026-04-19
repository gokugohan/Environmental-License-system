import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from apps.licenses.models import (
    LicenseCategory, LicenseType, LicenseApplication, IssuedLicense
)
from apps.core.models import Municipality, AdministrativePost, Suku

User = get_user_model()

# Approximate centers for Timor-Leste Municipalities
MUNICIPALITY_CENTERS = {
    "Dili": (-8.5586, 125.5736),
    "Liquica": (-8.5942, 125.3278),
    "Baucau": (-8.4711, 126.4525),
    "Manatuto": (-8.5114, 126.0131),
    "Ermera": (-8.7525, 125.4372),
    "Covalima": (-9.2024, 125.2536),
    "Viqueque": (-8.8711, 126.3711),
    "Bobonaro": (-8.9711, 125.2211),
    "Oecusse": (-9.2011, 124.3711),
    "Manufahi": (-9.0011, 125.6511),
    "Lautem": (-8.4211, 127.0211),
    "Aileu": (-8.7311, 125.5711),
    "Ainaro": (-9.0211, 125.5111),
    "Atauro": (-8.2311, 125.6011),
}

class Command(BaseCommand):
    help = 'Seeds the database with realistic license applications'

    def handle(self, *args, **options):
        self.stdout.write('Seeding high-accuracy geographic applications...')

        # 1. Get users
        applicant = User.objects.filter(user_type='applicant').first() or User.objects.filter(is_superuser=False).first()
        staff = User.objects.filter(user_type='staff').first() or User.objects.filter(is_superuser=True).first()

        if not applicant or not staff:
            self.stdout.write(self.style.ERROR('Required users (applicant/staff) not found.'))
            return

        # 2. Get license types
        license_types = list(LicenseType.objects.filter(is_active=True))
        if not license_types:
            self.stdout.write(self.style.ERROR('License types not found.'))
            return

        # 3. Project data lists
        projects = [
            ("Dili Waterfront Development", "Dili", "Large scale coastal urban development."),
            ("Liquica Solar Array Phase 1", "Liquica", "50ha solar panels for renewable energy."),
            ("Aitana Coffee Processing Hub", "Ermera", "Industrial coffee drying and packaging facility."),
            ("Baucau Cement Factory Expansion", "Baucau", "Modernization and expansion of production lines."),
            ("Atauro Eco-Resort & Spa", "Atauro", "Sustainable luxury tourism development."),
            ("Manatuto Irrigation Network", "Manatuto", "Agricultural water management system."),
            ("Ermera Highlands Highway", "Ermera", "Construction of 15km improved roadway."),
            ("Covalima Oil Logistics Base", "Covalima", "Support facility for offshore operations."),
            ("Viqueque Timber Mill", "Viqueque", "Sustainable forestry processing center."),
            ("Bobonaro Poultry Farm", "Bobonaro", "High-capacity poultry facility."),
            ("Oecusse Airport Hangar", "Oecusse", "Regional aviation maintenance facility."),
            ("Manufahi Sugar Refinery", "Manufahi", "Processing plant for local sugarcane."),
            ("Lautem Cultural Heritage Center", "Lautem", "Museum and tourism facility."),
            ("Dili Waste-to-Energy Plant", "Dili", "Integrated solid waste and power generation."),
            ("Liquica Deep Sea Port", "Liquica", "Expansion of port facilities.")
        ]

        # 4. Status distribution
        statuses = [
            'draft', 'submitted', 'under_review', 'under_review',
            'inspection_scheduled', 'inspection_completed',
            'approved', 'approved', 'rejected', 'license_issued'
        ]

        count = 0
        for i, (name, muni_name, desc) in enumerate(projects):
            lt = random.choice(license_types)
            
            # Hierarchical Geographic Selection
            try:
                muni = Municipality.objects.get(name__icontains=muni_name)
                # Pick a random suku from this municipality
                available_sukus = Suku.objects.filter(administrative_post__municipality=muni)
                if available_sukus.exists():
                    suku = random.choice(available_sukus)
                    admin_post = suku.administrative_post
                else:
                    suku = None
                    admin_post = None
            except Municipality.DoesNotExist:
                muni = Municipality.objects.first()
                suku = None
                admin_post = None

            status = statuses[i % len(statuses)]
            
            # High Accuracy Coordinates
            center = MUNICIPALITY_CENTERS.get(muni_name, (-8.8742, 125.7275))
            lat = center[0] + random.uniform(-0.015, 0.015)
            lng = center[1] + random.uniform(-0.015, 0.015)

            # Create application
            app = LicenseApplication.objects.create(
                applicant=applicant,
                license_type=lt,
                project_name=name,
                project_description=desc,
                project_location=f"{suku.name if suku else muni_name} Area, Technical Sector {random.randint(1,10)}",
                municipality=muni,
                administrative_post=admin_post,
                suku=suku,
                company_name=f"{name.split()[0]} Holdings Lda",
                contact_person=f"Contact Person {i+1}",
                contact_email=f"contact{i+1}@els.gov.tl",
                contact_phone=f"+670 {random.randint(77000000, 78999999)}",
                status=status,
                estimated_investment_usd=random.randint(100000, 5000000),
                expected_workers=random.randint(10, 200),
                project_area_hectares=round(random.uniform(1.0, 150.0), 2),
                latitude=round(lat, 6),
                longitude=round(lng, 6)
            )

            # Set timestamps
            base_date = timezone.now() - timedelta(days=random.randint(5, 90))
            app.created_at = base_date
            
            if status != 'draft':
                app.submitted_at = base_date + timedelta(days=random.randint(1, 3))
            
            if status in ['under_review', 'inspection_scheduled', 'inspection_completed', 'approved', 'license_issued', 'rejected']:
                app.assigned_reviewer = staff
            
            app.save()

            if status == 'license_issued':
                expiry = timezone.now() + timedelta(days=365 * lt.validity_years)
                IssuedLicense.objects.create(
                    application=app,
                    license_number=f"LIC-{lt.code}-{timezone.now().year}-{app.id:04d}",
                    issued_by=staff,
                    issued_date=(timezone.now() - timedelta(days=random.randint(1, 5))).date(),
                    expiry_date=expiry.date(),
                    is_active=True
                )

            count += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully re-seeded {count} projects with high-accuracy coordinates.'))
