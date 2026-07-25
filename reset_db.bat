@echo off
echo Resetting database...

:: Remove existing database file
del /f /q mentor_mint.db 2>nul

:: Create new database file
echo. > mentor_mint.db

:: Run migrations
echo.
echo Running migrations...
python manage.py migrate

:: Create superuser
echo.
echo Creating superuser...
echo from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'admin123') if not User.objects.filter(username='admin').exists() else None | python manage.py shell

echo.
echo Database reset complete!
pause
