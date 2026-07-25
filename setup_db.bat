@echo off
echo Setting up database...
python scripts\setup_database.py
if errorlevel 1 (
    echo Error: Database setup failed
    exit /b 1
)
echo Setup complete!
echo You can now run the development server with: python manage.py runserver
