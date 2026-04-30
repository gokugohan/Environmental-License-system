web: python manage.py migrate && python manage.py seed_data && python manage.py seed_applications && python manage.py collectstatic --noinput && gunicorn config.wsgi --bind 0.0.0.0:$PORT
