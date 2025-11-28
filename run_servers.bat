@echo off
echo Starting Steganography Suite Servers...
echo.

echo Starting Django server...
start "Django Server" cmd /k "python manage.py runserver"

echo Waiting 3 seconds for Django to start...
timeout /t 3 /nobreak > nul

echo Starting Next.js server...
start "Next.js Server" cmd /k "cd Frontend && npm run dev"

echo.
echo Both servers are starting...
echo Django: http://localhost:8000
echo Next.js: http://localhost:3000
echo.
echo Press any key to exit this window...
pause > nul
