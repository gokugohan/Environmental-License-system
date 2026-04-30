import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.accounts.models import User

def create_admin():
    username = 'admin@example.com' # Since your AUTH_USER_MODEL uses email as username
    password = 'Admin123!'
    
    if not User.objects.filter(email=username).exists():
        User.objects.create_superuser(email=username, password=password)
        print(f"Superuser {username} created successfully!")
    else:
        print(f"Superuser {username} already exists.")

if __name__ == "__main__":
    create_admin()
