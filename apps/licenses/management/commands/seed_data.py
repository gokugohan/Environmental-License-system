"""
Management command to seed initial data for ANLA Environmental Licensing System.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.licenses.models import LicenseCategory, LicenseType

User = get_user_model()


CATEGORIES = [
    {
        'code': 'EIA',
        'name': 'Environmental Impact Assessment',
        'name_pt': 'Avaliação de Impacto Ambiental',
        'name_tet': 'Avaliasaun Impaktu Ambiental',
        'description': 'Assessment of environmental impacts for major development projects.',
        'icon': 'bi-clipboard-check',
        'order': 1,
    },
    {
        'code': 'CONST',
        'name': 'Building & Construction',
        'name_pt': 'Construção e Edificação',
        'name_tet': 'Konstrusaun no Edifikasaun',
        'description': 'Licenses for building construction and infrastructure development.',
        'icon': 'bi-building',
        'order': 2,
    },
    {
        'code': 'IND',
        'name': 'Industrial & Manufacturing',
        'name_pt': 'Industrial e Manufatura',
        'name_tet': 'Industrial no Manufatura',
        'description': 'Licenses for factories, processing plants, and industrial operations.',
        'icon': 'bi-gear-fill',
        'order': 3,
    },
    {
        'code': 'MIN',
        'name': 'Mining & Extraction',
        'name_pt': 'Mineração e Extração',
        'name_tet': 'Minerasaun no Extraksaun',
        'description': 'Licenses for mining, quarrying, and natural resource extraction.',
        'icon': 'bi-gem',
        'order': 4,
    },
    {
        'code': 'AGRI',
        'name': 'Agriculture & Forestry',
        'name_pt': 'Agricultura e Silvicultura',
        'name_tet': 'Agrikultura no Floresta',
        'description': 'Licenses for agricultural projects and forestry activities.',
        'icon': 'bi-tree-fill',
        'order': 5,
    },
    {
        'code': 'TOUR',
        'name': 'Tourism & Hospitality',
        'name_pt': 'Turismo e Hotelaria',
        'name_tet': 'Turizmu no Ospitalidade',
        'description': 'Licenses for tourism developments, hotels, and eco-tourism projects.',
        'icon': 'bi-camera-fill',
        'order': 6,
    },
    {
        'code': 'WASTE',
        'name': 'Waste Management',
        'name_pt': 'Gestão de Resíduos',
        'name_tet': 'Jestaun Lixu',
        'description': 'Licenses for waste collection, treatment, and disposal operations.',
        'icon': 'bi-recycle',
        'order': 7,
    },
    {
        'code': 'WATER',
        'name': 'Water & Aquatic Resources',
        'name_pt': 'Recursos Hídricos e Aquáticos',
        'name_tet': 'Bee no Rekursu Akuatiku',
        'description': 'Licenses for water use, irrigation systems, and aquatic activities.',
        'icon': 'bi-water',
        'order': 8,
    },
]

LICENSE_TYPES = [
    # EIA
    {
        'category_code': 'EIA',
        'code': 'EIA-CAT-A',
        'name': 'Category A – Full Environmental Impact Assessment',
        'name_pt': 'Categoria A – Avaliação de Impacto Ambiental Completa',
        'name_tet': 'Kategoria A – Avaliasaun Impaktu Ambiental Kompletu',
        'risk_level': 'very_high',
        'fee_amount': 2000.00,
        'processing_days': 90,
        'validity_years': 5,
        'required_documents': 'Project Proposal\nEnvironmental Impact Study (Full)\nLand Ownership Certificate\nCompany Registration\nTechnical Drawings\nFinancial Capacity Proof\nMap/GPS Coordinates\nSite Photos',
    },
    {
        'category_code': 'EIA',
        'code': 'EIA-CAT-B',
        'name': 'Category B – Initial Environmental Examination',
        'name_pt': 'Categoria B – Exame Ambiental Inicial',
        'name_tet': 'Kategoria B – Ezame Ambiental Inisial',
        'risk_level': 'high',
        'fee_amount': 800.00,
        'processing_days': 45,
        'validity_years': 3,
        'required_documents': 'Project Proposal\nInitial Environmental Examination Report\nLand Ownership Certificate\nCompany Registration\nSite Photos',
    },
    # CONST
    {
        'category_code': 'CONST',
        'code': 'CONST-RES',
        'name': 'Residential Building License',
        'name_pt': 'Licença de Construção Residencial',
        'name_tet': 'Lisensa Konstrusaun Residensial',
        'risk_level': 'low',
        'fee_amount': 150.00,
        'processing_days': 21,
        'validity_years': 2,
        'required_documents': 'Architectural Plans\nLand Ownership Certificate\nEngineering Calculations\nSite Photos',
    },
    {
        'category_code': 'CONST',
        'code': 'CONST-COM',
        'name': 'Commercial Building License',
        'name_pt': 'Licença de Construção Comercial',
        'name_tet': 'Lisensa Konstrusaun Komersial',
        'risk_level': 'medium',
        'fee_amount': 500.00,
        'processing_days': 30,
        'validity_years': 3,
        'required_documents': 'Architectural Plans\nLand Ownership Certificate\nEngineering Calculations\nEnvironmental Assessment\nCompany Registration\nSite Photos',
    },
    {
        'category_code': 'CONST',
        'code': 'CONST-INFRA',
        'name': 'Infrastructure Development License',
        'name_pt': 'Licença de Desenvolvimento de Infraestrutura',
        'name_tet': 'Lisensa Dezenvolvimentu Infraestrutura',
        'risk_level': 'high',
        'fee_amount': 1200.00,
        'processing_days': 60,
        'validity_years': 5,
        'required_documents': 'Engineering Designs\nEnvironmental Impact Study\nLand Rights Documentation\nConstruction Schedule\nSite Photos\nGPS Coordinates',
    },
    # IND
    {
        'category_code': 'IND',
        'code': 'IND-SMALL',
        'name': 'Small Industry / Cottage Industry License',
        'name_pt': 'Licença de Pequena Indústria',
        'name_tet': 'Lisensa Indústria Ki\'ik',
        'risk_level': 'medium',
        'fee_amount': 300.00,
        'processing_days': 30,
        'validity_years': 2,
        'required_documents': 'Business Registration\nFactory Layout Plan\nWaste Management Plan\nSite Photos',
    },
    {
        'category_code': 'IND',
        'code': 'IND-LARGE',
        'name': 'Large Industry / Manufacturing Plant License',
        'name_pt': 'Licença de Grande Indústria',
        'name_tet': 'Lisensa Indústria Boot',
        'risk_level': 'very_high',
        'fee_amount': 3000.00,
        'processing_days': 90,
        'validity_years': 5,
        'required_documents': 'Full EIA Report\nFactory Layout\nWaste Treatment Plan\nEmissions Assessment\nCompany Registration\nTechnical Specifications',
    },
    # MIN
    {
        'category_code': 'MIN',
        'code': 'MIN-QUARRY',
        'name': 'Quarrying / Sand & Gravel Extraction License',
        'name_pt': 'Licença de Extração de Pedreira / Areia e Cascalho',
        'name_tet': 'Lisensa Extraksaun Pedra no Rai-henek',
        'risk_level': 'high',
        'fee_amount': 1500.00,
        'processing_days': 60,
        'validity_years': 3,
        'required_documents': 'Full EIA Report\nMining Plan\nLand Rights\nReclamation Plan\nCompany Registration\nTechnical Assessment',
    },
    {
        'category_code': 'MIN',
        'code': 'MIN-MINERAL',
        'name': 'Mineral Mining License',
        'name_pt': 'Licença de Mineração Mineral',
        'name_tet': 'Lisensa Minerasaun Mineral',
        'risk_level': 'very_high',
        'fee_amount': 5000.00,
        'processing_days': 120,
        'validity_years': 5,
        'required_documents': 'Comprehensive EIA\nGeological Survey\nMining Plan\nRehabilitation Bond\nCompany Registration\nFinancial Capacity\nCommunity Consultation Report',
    },
    # AGRI
    {
        'category_code': 'AGRI',
        'code': 'AGRI-FARM',
        'name': 'Agricultural Farm License',
        'name_pt': 'Licença de Exploração Agrícola',
        'name_tet': 'Lisensa Agrikultura',
        'risk_level': 'low',
        'fee_amount': 100.00,
        'processing_days': 21,
        'validity_years': 2,
        'required_documents': 'Land Ownership/Use Rights\nFarm Plan\nSite Photos',
    },
    {
        'category_code': 'AGRI',
        'code': 'AGRI-TIMBER',
        'name': 'Timber / Forestry License',
        'name_pt': 'Licença de Exploração Florestal',
        'name_tet': 'Lisensa Florestal',
        'risk_level': 'high',
        'fee_amount': 1000.00,
        'processing_days': 60,
        'validity_years': 3,
        'required_documents': 'Forest Management Plan\nEIA Report\nLand Rights\nReforestation Plan\nCommunity Agreement',
    },
    # TOUR
    {
        'category_code': 'TOUR',
        'code': 'TOUR-HOTEL',
        'name': 'Hotel / Resort Development License',
        'name_pt': 'Licença de Desenvolvimento Hoteleiro',
        'name_tet': 'Lisensa Dezenvolvimentu Hótelu',
        'risk_level': 'medium',
        'fee_amount': 800.00,
        'processing_days': 45,
        'validity_years': 5,
        'required_documents': 'Environmental Assessment\nArchitectural Plans\nLand Rights\nWaste Management Plan\nWater Supply Plan',
    },
    {
        'category_code': 'TOUR',
        'code': 'TOUR-ECO',
        'name': 'Eco-Tourism License',
        'name_pt': 'Licença de Ecoturismo',
        'name_tet': 'Lisensa Ecoturizmu',
        'risk_level': 'low',
        'fee_amount': 200.00,
        'processing_days': 30,
        'validity_years': 2,
        'required_documents': 'Project Proposal\nEnvironmental Impact Screening\nLand Rights\nCommunity Agreement',
    },
    # WASTE
    {
        'category_code': 'WASTE',
        'code': 'WASTE-COL',
        'name': 'Waste Collection & Transport License',
        'name_pt': 'Licença de Recolha e Transporte de Resíduos',
        'name_tet': 'Lisensa Koleksaun no Transporte Lixu',
        'risk_level': 'medium',
        'fee_amount': 400.00,
        'processing_days': 30,
        'validity_years': 2,
        'required_documents': 'Business Registration\nVehicle Fleet Documents\nWaste Handling Plan\nDisposal Site Agreement',
    },
    {
        'category_code': 'WASTE',
        'code': 'WASTE-TREAT',
        'name': 'Waste Treatment / Disposal Facility License',
        'name_pt': 'Licença de Tratamento / Eliminação de Resíduos',
        'name_tet': 'Lisensa Tratamentu no Eliminasaun Lixu',
        'risk_level': 'very_high',
        'fee_amount': 2500.00,
        'processing_days': 90,
        'validity_years': 5,
        'required_documents': 'Full EIA\nFacility Design\nGroundwater Assessment\nEmergency Response Plan\nCompany Registration',
    },
    # WATER
    {
        'category_code': 'WATER',
        'code': 'WATER-IRR',
        'name': 'Irrigation / Water Use License',
        'name_pt': 'Licença de Irrigação / Uso de Água',
        'name_tet': 'Lisensa Irrigasaun no Uzu Bee',
        'risk_level': 'medium',
        'fee_amount': 250.00,
        'processing_days': 30,
        'validity_years': 3,
        'required_documents': 'Water Source Assessment\nIrrigation Plan\nLand Rights\nHydrology Study',
    },
    {
        'category_code': 'WATER',
        'code': 'WATER-AQUA',
        'name': 'Aquaculture License',
        'name_pt': 'Licença de Aquacultura',
        'name_tet': 'Lisensa Aquakultura',
        'risk_level': 'medium',
        'fee_amount': 500.00,
        'processing_days': 45,
        'validity_years': 3,
        'required_documents': 'Environmental Assessment\nAquaculture Management Plan\nWater Quality Analysis\nCompany Registration',
    },
]


class Command(BaseCommand):
    help = 'Seed initial data for ANLA – License Categories, Types, and demo users'

    def add_arguments(self, parser):
        parser.add_argument(
            '--no-users',
            action='store_true',
            help='Skip creating demo users',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('Seeding ANLA initial data...'))

        # Create License Categories
        self.stdout.write('Creating license categories...')
        category_map = {}
        for cat_data in CATEGORIES:
            cat, created = LicenseCategory.objects.update_or_create(
                code=cat_data['code'],
                defaults={k: v for k, v in cat_data.items() if k != 'code'},
            )
            category_map[cat_data['code']] = cat
            status = 'Created' if created else 'Updated'
            self.stdout.write(f'  {status}: {cat.code} – {cat.name}')

        # Create License Types
        self.stdout.write('Creating license types...')
        for lt_data in LICENSE_TYPES:
            cat_code = lt_data.pop('category_code')
            category = category_map.get(cat_code)
            if not category:
                self.stdout.write(self.style.WARNING(f'  Skipping – category {cat_code} not found'))
                continue
            lt, created = LicenseType.objects.update_or_create(
                code=lt_data['code'],
                defaults={**{k: v for k, v in lt_data.items() if k != 'code'}, 'category': category},
            )
            status = 'Created' if created else 'Updated'
            self.stdout.write(f'  {status}: {lt.code}')

        # Create demo users
        if not options['no_users']:
            self.stdout.write('Creating demo users...')

            users = [
                {
                    'username': 'admin',
                    'email': 'admin@anla.gov.tl',
                    'first_name': 'System',
                    'last_name': 'Administrator',
                    'user_type': 'admin',
                    'is_staff': True,
                    'is_superuser': True,
                },
                {
                    'username': 'staff01',
                    'email': 'staff01@anla.gov.tl',
                    'first_name': 'Maria',
                    'last_name': 'da Silva',
                    'user_type': 'staff',
                    'is_staff': False,
                },
                {
                    'username': 'inspector01',
                    'email': 'inspector01@anla.gov.tl',
                    'first_name': 'Jose',
                    'last_name': 'Guterres',
                    'user_type': 'inspector',
                    'is_staff': False,
                },
                {
                    'username': 'applicant01',
                    'email': 'applicant01@example.com',
                    'first_name': 'João',
                    'last_name': 'Carvalho',
                    'user_type': 'applicant',
                    'organization': 'Carvalho Construction Lda',
                    'phone': '+670 7712 3456',
                    'district': 'dili',
                    'is_staff': False,
                },
            ]

            for user_data in users:
                extra = {k: v for k, v in user_data.items() if k not in ['username', 'email', 'is_staff', 'is_superuser']}
                user, created = User.objects.get_or_create(
                    username=user_data['username'],
                    defaults={
                        'email': user_data['email'],
                        'is_staff': user_data.get('is_staff', False),
                        'is_superuser': user_data.get('is_superuser', False),
                        **extra,
                    },
                )
                if created:
                    user.set_password('anla2024!')
                    user.save()
                    self.stdout.write(f'  Created user: {user.username} (password: anla2024!)')
                else:
                    self.stdout.write(f'  Already exists: {user.username}')

        self.stdout.write(self.style.SUCCESS(
            '\n✓ Seeding complete!\n'
            f'  - {LicenseCategory.objects.count()} license categories\n'
            f'  - {LicenseType.objects.count()} license types\n'
            f'  - Demo users: admin / staff01 / inspector01 / applicant01 (password: anla2024!)\n'
        ))
