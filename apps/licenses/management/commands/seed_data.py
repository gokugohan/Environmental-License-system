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
        settings.institution_name = 'Environmental Licensing Authority'
        settings.institution_name_pt = 'Autoridade de Licenciamento Ambiental'
        settings.institution_name_tet = 'Autoridade Lisensamentu Ambiental'
        
        # Localized Introductions
        settings.homepage_intro = 'Apply for environmental licenses online, track your application status, and receive your license digitally.'
        settings.homepage_intro_pt = 'Candidate-se a licenças ambientais online, acompanhe o estado da sua candidatura e receba a sua licença digitalmente.'
        settings.homepage_intro_tet = 'Aplika ba lisensa ambientál sira en-liña, akompaña ita-nia status aplikasaun, no simu ita-nia lisensa dijitalmente.'

        # SEO Metadata (English default)
        settings.meta_description = 'Official Environmental Licensing Portal of Timor-Leste. Submit and track industrial, construction, and environmental permits online.'
        settings.meta_description_pt = 'Portal Oficial de Licenciamento Ambiental de Timor-Leste. Submeta e acompanhe licenças industriais, de construção e ambientais online.'
        settings.meta_description_tet = 'Portál Ofisiál Lisensamentu Ambientál Timor-Leste nian. Submeta no akompaña lisensa industriál, konstrusaun no ambientál sira en-liña.'
        
        settings.meta_keywords = 'environmental license, timor-leste, ELMS, pollution control, industrial permit, environmental impact assessment'
        settings.meta_keywords_pt = 'licença ambiental, timor-leste, ELMS, controlo de poluição, licença industrial, avaliação de impacto ambiental'
        settings.meta_keywords_tet = 'lisensa ambientál, timor-leste, ELMS, kontrolu poluisaun, lisensa industriál, avaliasaun impaktu ambientál'

        # Contact Information
        settings.contact_email = 'info@anla.gov.tl'
        settings.contact_phone = '+670 333 1111'
        settings.contact_address = 'Avenida de Portugal, Dili, Timor-Leste'
        settings.office_hours = 'Monday–Friday: 8:00 AM – 5:30 PM'

        settings.save()
        self.stdout.write(self.style.SUCCESS('  [OK] Site Settings updated/seeded'))

        # 2. Users
        # (username, email, first_name, last_name, user_type, is_superuser)
        users_to_create = [
            ('admin',       'admin@els.gov.tl',       'System',    'Administrator', 'admin',    True),
            ('director01',  'director@els.gov.tl',    'Director',  'General',       'director', False),
            ('staff01',     'staff@els.gov.tl',       'Technical', 'Officer',       'staff',    False),
            ('inspector01', 'inspector@els.gov.tl',   'Field',     'Inspector',     'inspector',False),
            ('applicant01', 'applicant@company.com',  'Project',   'Proponent',     'applicant',False),
        ]

        password = 'els2024!'
        for username, email, first_name, last_name, user_type, is_super in users_to_create:
            user, created = User.objects.get_or_create(username=username, defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'user_type': user_type,
                'is_staff': is_super,
                'is_superuser': is_super,
            })
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'  [OK] User "{username}" ({user_type}) created'))
            else:
                self.stdout.write(f'  [--] User "{username}" already exists, skipping')

        # 3. License Categories
        categories_data = [
            (
                'Environmental Impact Assessment', 'Avaliação de Impacte Ambiental', 'Avaliasaun Impaktu Ambientál', 
                'EIA', 'bi-file-earmark-spreadsheet',
                'Projects requiring comprehensive environmental analysis and reporting to identify and mitigate potential adverse effects.',
                'Projetos que requerem análise ambiental abrangente e elaboração de relatórios para identificar e mitigar potenciais efeitos adversos.',
                'Projetu ne\'ebé presiza análize ambientál kompletu no relatóriu atu identifika no hamenus impaktu ladi\'ak.'
            ),
            (
                'Building & Construction', 'Construção e Edificação', 'Konstrusaun no Edifikasaun', 
                'CON', 'bi-building',
                'Regulation of civil engineering and architectural projects ensuring compliance with environmental standards during and after construction.',
                'Regulação de projetos de engenharia civil e arquitetura, garantindo a conformidade com as normas ambientais durante e após a construção.',
                'Regulasaun ba projetu enjenaria sivíl no arkitetura atu garante konformidade ho padroun ambientál sira durante no depoiz konstrusaun.'
            ),
            (
                'Industrial & Manufacturing', 'Indústria e Manufatura', 'Indústria no Manufatura', 
                'IND', 'bi-factory',
                'Licensing for factories and processing plants to manage emissions, waste, and resource usage effectively.',
                'Licenciamento de fábricas e unidades de processamento para gerir emissões, resíduos e utilização de recursos de forma eficaz.',
                'Lisensiamentu ba fábrika no planta prosesamentu atu jere emisaun, rezíduu, no uza rekursu ho efikas.'
            ),
            (
                'Mining & Extraction', 'Mineração e Extração', 'Mina no Estrasaun', 
                'MIN', 'bi-minecart-loaded',
                'Oversight of mineral, sand, and stone extraction activities to minimize ecological footprint and land degradation.',
                'Supervisão das atividades de extração de minerais, areia e pedra para minimizar a pegada ecológica e a degradação dos solos.',
                'Supervizaun ba atividade estrasaun minerál, rai-henek no fatuk atu hamenus pegada ekolójika no degradasaun rai.'
            ),
            (
                'Agriculture & Forestry', 'Agricultura e Silvicultura', 'Agrikultura no Silvikultura', 
                'AGR', 'bi-tree',
                'Governing commercial farming and timber activities to promote sustainable land use and biodiversity protection.',
                'Governação de atividades agrícolas comerciais e madeireiras para promover o uso sustentável da terra e a proteção da biodiversidade.',
                'Governasaun ba atividade agrikultura komersiál no ai-kameli atu promove uza rai sustentável no protesaun biodiversidade.'
            ),
            (
                'Tourism & Hospitality', 'Turismo e Hospitalidade', 'Turizmu no Ospitalidade', 
                'TOU', 'bi-tsunami',
                'Environmental management for resorts, hotels, and tourist attractions to preserve natural beauty and ecosystems.',
                'Gestão ambiental de resorts, hotéis e atrações turísticas para preservar a beleza natural e os ecossistemas.',
                'Jestaun ambientál ba rezort, otél, no fatin turizmu atu prezerva kmanek naturál no ekosistema sira.'
            ),
            (
                'Waste Management', 'Gestão de Resíduos', 'Jestaun ba Resídu', 
                'WAS', 'bi-trash3',
                'Standards for the collection, treatment, and disposal of industrial and municipal waste to prevent pollution.',
                'Normas para a recolha, tratamento e eliminação de resíduos industriais e urbanos para prevenir a poluição.',
                'Padroun ba kolesaun, tratamentu, no soe rezíduu industriál no munisipál atu prevene poluisaun.'
            ),
            (
                'Water & Aquatic Resources', 'Água e Recursos Aquáticos', 'Bee no Rekursu Akuátiku', 
                'WAT', 'bi-droplet',
                'Protection and management of groundwater, rivers, and marine areas affected by development activities.',
                'Proteção e gestão de águas subterrâneas, rios e áreas marinhas afetadas por atividades de desenvolvimento.',
                'Protesaun no jestaun ba bee-dalan, mota, no área tasi ne\'ebé hetan impaktu husi atividade dezenvolvimentu.'
            ),
        ]

        for name_en, name_pt, name_tet, code, icon, desc_en, desc_pt, desc_tet in categories_data:
            cat, created = LicenseCategory.objects.update_or_create(
                code=code, defaults={
                    'name': name_en, 
                    'name_pt': name_pt, 
                    'name_tet': name_tet, 
                    'icon': icon, 
                    'description': desc_en,
                    'description_pt': desc_pt,
                    'description_tet': desc_tet,
                    'is_active': True
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  [OK] Category "{name_en}" created'))
            else:
                self.stdout.write(self.style.SUCCESS(f'  [OK] Category "{name_en}" updated'))

        # 4. License Types (Sampling 17 as per README)
        # Mapping: Category Code -> [ (Type Name, Type Code, Risk, Fee, Days) ]
        types_data = {
            'EIA': [
                ('Category A - Major Environmental Impact', 'Categoria A - Grande Impacte Ambiental', 'Kategoria A - Impaktu Ambientál Boot', 'EIA-A', 'very_high', 1500, 180),
                ('Category B - Moderate Environmental Impact', 'Categoria B - Impacte Ambiental Moderado', 'Kategoria B - Impaktu Ambientál Moderadu', 'EIA-B', 'high', 750, 90),
                ('Category C - Minor Environmental Impact', 'Categoria C - Impacte Ambiental Menor', 'Kategoria C - Impaktu Ambientál Ki\'ik', 'EIA-C', 'medium', 250, 45),
            ],
            'CON': [
                ('Standard Construction Permit', 'Licença de Construção Standard', 'Lisensa ba Konstrusaun Standard', 'CON-STD', 'medium', 100, 30),
                ('Large-scale Infrastructure License', 'Licença de Infraestrutura de Grande Escala', 'Lisensa Infraestrutura Eskala Boot', 'CON-LGS', 'high', 500, 60),
            ],
            'IND': [
                ('Manufacturing Operational License', 'Licença Operacional de Manufatura', 'Lisensa Operasionál Manufatura', 'IND-OP', 'medium', 300, 45),
                ('Chemical Processing Permit', 'Licença de Processamento Químico', 'Lisensa ba Prosesamentu Kímiku', 'IND-CHEM', 'very_high', 1000, 120),
            ],
            'MIN': [
                ('Artisanal Mining License', 'Licença de Mineração Artesanal', 'Lisensa Mina Artesanál', 'MIN-ART', 'medium', 50, 30),
                ('Industrial Extraction License', 'Licença de Extração Industrial', 'Lisensa Estrasaun Industriál', 'MIN-IND', 'very_high', 2000, 180),
            ],
            'AGR': [
                ('Commercial Farming License', 'Licença de Agricultura Comercial', 'Lisensa Agrikultura Komersiál', 'AGR-COM', 'medium', 150, 45),
                ('Timber Extraction Permit', 'Licença de Extração de Madeira', 'Lisensa Estrasaun Ai', 'AGR-TIM', 'high', 400, 60),
            ],
            'TOU': [
                ('Hotel & Resort Environmental License', 'Licença Ambiental para Hotéis e Resorts', 'Lisensa Ambientál ba Otél', 'TOU-HOT', 'medium', 500, 45),
                ('Eco-Tourism Activity Permit', 'Licença de Atividade Ecoturística', 'Lisensa Atividade Eko-Turizmu', 'TOU-ECO', 'low', 100, 15),
            ],
            'WAS': [
                ('Industrial Waste Disposal', 'Eliminação de Resíduos Industriais', 'Soe Resídu Industriál', 'WAS-IND', 'high', 800, 60),
                ('Recycling Center Operational License', 'Licença Operacional de Centro de Reciclagem', 'Lisensa Sentru Resiklajen', 'WAS-REC', 'low', 200, 30),
            ],
            'WAT': [
                ('Groundwater Extraction Permit', 'Licença de Extração de Águas Subterrâneas', 'Lisensa Estrasaun Bee Dalan', 'WAT-GRN', 'medium', 300, 45),
                ('Marine Activity Environmental Authorization', 'Autorização Ambiental para Atividade Marinha', 'Autorizasaun Ambientál ba Atividade Tasi', 'WAT-MAR', 'high', 600, 60),
            ],
        }

        for cat_code, types in types_data.items():
            category = LicenseCategory.objects.get(code=cat_code)
            for name_en, name_pt, name_tet, code, risk, fee, days in types:
                lt, created = LicenseType.objects.get_or_create(
                    code=code,
                    defaults={
                        'category': category,
                        'name': name_en,
                        'name_pt': name_pt,
                        'name_tet': name_tet,
                        'risk_level': risk,
                        'fee_amount': fee,
                        'processing_days': days,
                        'is_active': True
                    }
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'    [+] Type: {name_en}'))

        # 5. Geography (Dependent data)
        self.stdout.write(self.style.HTTP_INFO('Calling seed_geography...'))
        call_command('seed_geography')

        self.stdout.write(self.style.SUCCESS('\nSystem seeding completed successfully.'))
        self.stdout.write(self.style.HTTP_INFO(f'\nDemo accounts (password: {password}):'))
        self.stdout.write(self.style.HTTP_INFO(f'  admin       / {password}  — Administrator (superuser)'))
        self.stdout.write(self.style.HTTP_INFO(f'  director01  / {password}  — Director / Approver'))
        self.stdout.write(self.style.HTTP_INFO(f'  staff01     / {password}  — Staff (technical officer)'))
        self.stdout.write(self.style.HTTP_INFO(f'  inspector01 / {password}  — Inspector'))
        self.stdout.write(self.style.HTTP_INFO(f'  applicant01 / {password}  — Applicant (project proponent)'))
