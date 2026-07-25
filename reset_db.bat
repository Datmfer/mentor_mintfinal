@echo off
echo Resetting database...
python scripts\reset_db.py
if errorlevel 1 (
    echo Error: Database reset failed
    exit /b 1
)
echo.
echo Database reset complete!
pause
