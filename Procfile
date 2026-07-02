release: python manage.py migrate
web: gunicorn lab_project.wsgi:application --bind 0.0.0.0:$PORT
