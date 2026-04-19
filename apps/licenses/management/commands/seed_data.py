import os
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth import get_user_model
from apps.licenses.models import LicenseCategory, LicenseType
from apps.core.models import SiteSettings

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed initial data (categories, types, demo users)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.HTTP_INFO('Starting system-wide seeding...'))

        # 1. Site Settings
        settings, created = SiteSettings.objects.get_or_create(id=1)
        settings.site_name = 'Environmental Licensing System'
        settings.site_short_name = 'ELS'
        settings.institution_name = 'National Environmental Licensing Authority'
        settings.institution_name_pt = 'Autoridade Nacional de Licenciamento Ambiental'
        settings.institution_name_tet = 'Autoridade Nasional Lisensamentu Ambiental'
        
        # Localized Introductions
        settings.homepage_intro = 'Apply for environmental licenses online, track your application status, and receive your license digitally.'
        settings.homepage_intro_pt = 'Candidate-se a licenças ambientais online, acompanhe o estado da sua candidatura e receba a sua licença digitalmente.'
        settings.homepage_intro_tet = 'Aplika ba lisensa ambientál sira en-liña, akompaña ita-nia status aplikasaun, no simu ita-nia lisensa dijitalmente.'

        # SEO Metadata (English default)
        settings.meta_description = 'Official Environmental Licensing Portal of Timor-Leste. Submit and track industrial, construction, and environmental permits online.'
        settings.meta_description_pt = 'Portal Oficial de Licenciamento Ambiental de Timor-Leste. Submeta e acompanhe licenças industriais, de construção e ambientais online.'
        settings.meta_description_tet = 'Portál Ofisiál Lisensamentu Ambientál Timor-Leste nian. Submeta no akompaña lisensa industriál, konstrusaun no ambientál sira en-liña.'
        
        settings.meta_keywords = 'environmental license, timor-leste, ANLA, pollution control, industrial permit, environmental impact assessment'
        settings.meta_keywords_pt = 'licença ambiental, timor-leste, ANLA, controlo de poluição, licença industrial, avaliação de impacto ambiental'
        settings.meta_keywords_tet = 'lisensa ambientál, timor-leste, ANLA, kontrolu poluisaun, lisensa industriál, avaliasaun impaktu ambientál'

        settings.save()
        self.stdout.write(self.style.SUCCESS('  [OK] Site Settings updated/seeded'))

        # 2. Users
        users_to_create = [
            ('admin', 'admin@els.gov.tl', 'Administrator', 'admin', True),
            ('staff01', 'staff@els.gov.tl', 'Official Staff', 'staff', False),
            ('inspector01', 'inspector@els.gov.tl', 'Field Inspector', 'inspector', False),
            ('applicant01', 'applicant@company.com', 'Project Proponent', 'applicant', False),
        ]

        password = 'anla2024!'
        for username, email, full_name, user_type, is_super in users_to_create:
            user, created = User.objects.get_or_create(username=username, defaults={
                'email': email,
                'first_name': full_name,
                'user_type': user_type,
                'is_staff': True if user_type in ['staff', 'inspector', 'admin'] else False,
                'is_superuser': is_super
            })
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'  [OK] User "{username}" created'))

        # 3. License Categories
        categories_data = [
            ('Environmental Impact Assessment', 'EIA', 'bi-file-earmark-spreadsheet'),
            ('Building & Construction', 'CON', 'bi-building'),
            ('Industrial & Manufacturing', 'IND', 'bi-factory'),
            ('Mining & Extraction', 'MIN', 'bi-minecart-loaded'),
            ('Agriculture & Forestry', 'AGR', 'bi-tree'),
            ('Tourism & Hospitality', 'TOU', 'bi-tsunami'),
            ('Waste Management', 'WAS', 'bi-trash3'),
            ('Water & Aquatic Resources', 'WAT', 'bi-droplet'),
        ]

        for name, code, icon in categories_data:
            cat, created = LicenseCategory.objects.get_or_create(
                code=code, defaults={'name': name, 'icon': icon, 'is_active': True}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  [OK] Category "{name}" created'))

        # 4. License Types (Sampling 17 as per README)
        # Mapping: Category Code -> [ (Type Name, Type Code, Risk, Fee, Days) ]
        types_data = {
            'EIA': [
                ('Category A - Major Environmental Impact', 'EIA-A', 'very_high', 1500, 180),
                ('Category B - Moderate Environmental Impact', 'EIA-B', 'high', 750, 90),
                ('Category C - Minor Environmental Impact', 'EIA-C', 'medium', 250, 45),
            ],
            'CON': [
                ('Standard Construction Permit', 'CON-STD', 'medium', 100, 30),
                ('Large-scale Infrastructure License', 'CON-LGS', 'high', 500, 60),
            ],
            'IND': [
                ('Manufacturing Operational License', 'IND-OP', 'medium', 300, 45),
                ('Chemical Processing Permit', 'IND-CHEM', 'very_high', 1000, 120),
            ],
            'MIN': [
                ('Artisanal Mining License', 'MIN-ART', 'medium', 50, 30),
                ('Industrial Extraction License', 'MIN-IND', 'very_high', 2000, 180),
            ],
            'AGR': [
                ('Commercial Farming License', 'AGR-COM', 'medium', 150, 45),
                ('Timber Extraction Permit', 'AGR-TIM', 'high', 400, 60),
            ],
            'TOU': [
                ('Hotel & Resort Environmental License', 'TOU-HOT', 'medium', 500, 45),
                ('Eco-Tourism Activity Permit', 'TOU-ECO', 'low', 100, 15),
            ],
            'WAS': [
                ('Industrial Waste Disposal', 'WAS-IND', 'high', 800, 60),
                ('Recycling Center Operational License', 'WAS-REC', 'low', 200, 30),
            ],
            'WAT': [
                ('Groundwater Extraction Permit', 'WAT-GRN', 'medium', 300, 45),
                ('Marine Activity Environmental Authorization', 'WAT-MAR', 'high', 600, 60),
            ],
        }

        for cat_code, types in types_data.items():
            category = LicenseCategory.objects.get(code=cat_code)
            for name, code, risk, fee, days in types:
                lt, created = LicenseType.objects.get_or_create(
                    code=code,
                    defaults={
                        'category': category,
                        'name': name,
                        'risk_level': risk,
                        'fee_amount': fee,
                        'processing_days': days,
                        'is_active': True
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'    [+] Type: {name}'))

        # 5. Geography (Dependent data)
        self.stdout.write(self.style.HTTP_INFO('Calling seed_geography...'))
        call_command('seed_geography')

        self.stdout.write(self.style.SUCCESS('\nSystem seeding completed successfully.'))
        self.stdout.write(self.style.HTTP_INFO(f'Demo Admin Account: admin / {password}'))
