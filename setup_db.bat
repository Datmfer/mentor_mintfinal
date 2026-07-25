@echo off
echo Setting up database...

:: Create database file
if not exist db.sqlite3 (
    echo Creating database file...
    type nul > db.sqlite3
    if errorlevel 1 (
        echo Error: Failed to create database file
        exit /b 1
    )
    echo Database file created successfully
) else (
    echo Database file already exists
)

echo Running migrations...
python manage.py migrate

if errorlevel 1 (
    echo Error: Failed to run migrations
    exit /b 1
)

echo Creating superuser...
echo from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'admin123') if not User.objects.filter(username='admin').exists() else None | python manage.py shell

echo Setup complete!
echo You can now run the development server with: python manage.py runserver
