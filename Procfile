release: python manage.py migrate && python manage.py shell -c "from django.contrib.auth import get_user_model; U=get_user_model(); U.objects.filter(username='admin').exists() or U.objects.create_superuser('admin','admin@example.com','ChangeMe123!')"
   web: gunicorn lab_project.wsgi:application --bind 0.0.0.0:$PORT
