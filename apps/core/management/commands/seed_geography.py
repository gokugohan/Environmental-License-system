from django.core.management.base import BaseCommand
from apps.core.models import Municipality, AdministrativePost, Suku

class Command(BaseCommand):
    help = 'Seeds Timor-Leste administrative geography (Municipalities, Posts, Sukus)'

    def handle(self, *args, **options):
        self.stdout.write('Cleaning up old geography data...')
        Suku.objects.all().delete()
        AdministrativePost.objects.all().delete()
        Municipality.objects.all().delete()
        
        self.stdout.write('Seeding geography data...')
        
        data = {
            'Aileu': {
                'code': 'MUN-AILEU',
                'posts': {
                    'Aileu Vila': ['Liurai', 'Aisirimou', 'Saboria'],
                    'Laulara': ['Cotolau', 'Madabeno', 'Talitu'],
                    'Lequidoe': ['Acubilitoho', 'Bereleu', 'Faturilau'],
                    'Remexio': ['Acumau', 'Fadiloco', 'Hautoho'],
                }
            },
            'Ainaro': {
                'code': 'MUN-AINARO',
                'posts': {
                    'Ainaro Vila': ['Ainaro', 'Cassa', 'Manutaci'],
                    'Hato-Udo': ['Leolaco', 'Beicalau'],
                    'Hatu-Builico': ['Mulo', 'Mauchiga'],
                    'Maubisse': ['Maubisse Vila', 'Aituto', 'Horai-Quic'],
                }
            },
            'Ataúro': {
                'code': 'MUN-ATAURO',
                'posts': {
                    'Ataúro': ['Beloi', 'Biqueli', 'Macadade', 'Maquili', 'Vila Maumeta'],
                }
            },
            'Baucau': {
                'code': 'MUN-BAUCAU',
                'posts': {
                    'Baucau Vila': ['Bahu', 'Caibada', 'Seical'],
                    'Baguia': ['Alaua Leten', 'Defawasi', 'Larisula'],
                    'Laga': ['Atulari', 'Libagua', 'Saelari'],
                    'Quelicai': ['Abafala', 'Afonso Castro', 'Lacoliu'],
                    'Vemasse': ['Caicua', 'Loilubo', 'Ostico'],
                    'Venilale': ['Bado-Ho\'o', 'Fatulia', 'Wailaha'],
                }
            },
            'Bobonaro': {
                'code': 'MUN-BOBONARO',
                'posts': {
                    'Maliana': ['Holsa', 'Lahomea', 'Ritabou'],
                    'Atabae': ['Aidabaleten', 'Atabae', 'Rairobo'],
                    'Balibo': ['Balibo Vila', 'Batugade', 'Cowa'],
                    'Bobonaro': ['Ai-Assa', 'Bobonaro', 'Lourba'],
                    'Cailaco': ['Goulolo', 'Guenu Lai', 'Meligo'],
                    'Lolotoe': ['Deudet', 'Gildapil', 'Lontas'],
                }
            },
            'Covalima': {
                'code': 'MUN-COVALIMA',
                'posts': {
                    'Suai': ['Camenaça', 'Debos', 'Labarai'],
                    'Fatululic': ['Fatululic', 'Taroman'],
                    'Fatumean': ['Belulic Leten', 'Fatumean', 'Nanu'],
                    'Fohorem': ['Fohorem', 'Laktos'],
                    'Maucatar': ['Belemau', 'Holpilat', 'Ogues'],
                    'Tilomar': ['Beiseuc', 'Casabauc', 'Maudemo'],
                    'Zumalai': ['Fatuleto', 'Lepa', 'Mape'],
                }
            },
            'Dili': {
                'code': 'MUN-DILI',
                'posts': {
                    'Dom Aleixo': ['Bairro Pite', 'Comoro', 'Fatuhada'],
                    'Cristo Rei': ['Becora', 'Bidau Santana', 'Metiaut'],
                    'Nain Feto': ['Gricenfor', 'Lahane Oriental', 'Santa Cruz'],
                    'Vera Cruz': ['Caicoli', 'Colmera', 'Motael'],
                    'Metinaro': ['Duyung', 'Sabuli'],
                }
            },
            'Ermera': {
                'code': 'MUN-ERMERA',
                'posts': {
                    'Gleno (Ermera)': ['Riheu', 'Talimoro'],
                    'Atsabe': ['Atasabe Vila', 'Batumanu'],
                    'Hatulia': ['Hatulia Vila', 'Manusae'],
                    'Letefoho': ['Letefoho Vila', 'Catrai Caraic'],
                    'Railaco': ['Railaco Vila', 'Fatuquero'],
                }
            },
            'Lautem': {
                'code': 'MUN-LAUTEM',
                'posts': {
                    'Lospalos': ['Fuiloro', 'Home', 'Leuro'],
                    'Iliomar': ['Iliomar I', 'Iliomar II'],
                    'Luro': ['Afabubo', 'Cotamutu'],
                    'Muro': ['Bauro', 'Com'],
                    'Tutuala': ['Tutuala', 'Mehara'],
                }
            },
            'Liquiçá': {
                'code': 'MUN-LIQUICA',
                'posts': {
                    'Liquiçá Vila': ['Dato', 'Loidahar'],
                    'Bazartete': ['Bazartete Vila', 'Ulmera'],
                    'Maubara': ['Maubara Vila', 'Vaviquinia'],
                }
            },
            'Manatuto': {
                'code': 'MUN-MANATUTO',
                'posts': {
                    'Manatuto Vila': ['Aituas', 'Criado'],
                    'Barique': ['Barique', 'Fatuqueero'],
                    'Laclo': ['Lacumesac', 'Uma Naric'],
                    'Laclubar': ['Fatumaquerec', 'Orlalan'],
                    'Laleia': ['Haturalan', 'Lifau'],
                    'Soibada': ['Fatumaquerec', 'Leo-Hat'],
                }
            },
            'Manufahi': {
                'code': 'MUN-MANUFAHI',
                'posts': {
                    'Same': ['Letefoho', 'Holarua'],
                    'Alas': ['Alas Vila', 'Maha-Quidan'],
                    'Fatuberlio': ['Fatuberlio Vila', 'Bubussuso'],
                    'Turiscai': ['Turiscai Vila', 'Manumera'],
                }
            },
            'Oecusse': {
                'code': 'MUN-OECUSSE',
                'posts': {
                    'Pante Macassar': ['Costa', 'Nipane', 'Cunha'],
                    'Nitibe': ['Banafi', 'Usitaco'],
                    'Oesilo': ['Bebometo', 'Usitasae'],
                    'Passabe': ['Abani', 'Malelat'],
                }
            },
            'Viqueque': {
                'code': 'MUN-VIQUEQUE',
                'posts': {
                    'Viqueque Vila': ['Caraubalo', 'Fatuwere'],
                    'Lacluta': ['Ahic', 'Laline'],
                    'Ossu': ['Ossu de Cima', 'Wabere'],
                    'Uatolari': ['Afaloicai', 'Babulo'],
                    'Uatucarbau': ['Irabin de Baixo', 'Bahatata'],
                }
            }
        }

        for mun_name, mun_data in data.items():
            mun, _ = Municipality.objects.get_or_create(
                name=mun_name,
                defaults={'code': mun_data['code']}
            )
            self.stdout.write(f'Processing Municipality: {mun_name}')
            
            for post_name, sukus in mun_data['posts'].items():
                p_code = f"AP-{mun_data['code'].replace('MUN-', '')}-{post_name.upper().replace(' ', '-')}"
                post, _ = AdministrativePost.objects.get_or_create(
                    municipality=mun,
                    name=post_name,
                    defaults={'code': p_code}
                )
                
                for suku_name in sukus:
                    s_code = f"S-{p_code.replace('AP-', '')}-{suku_name.upper().replace(' ', '-')}"
                    Suku.objects.get_or_create(
                        administrative_post=post,
                        name=suku_name,
                        defaults={'code': s_code}
                    )

        self.stdout.write(self.style.SUCCESS('Successfully seeded geography data!'))
