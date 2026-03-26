@echo off
echo ========================================
echo Starting Odoo with Docker
echo ========================================
echo.
echo 1. Make sure Docker Desktop is running
echo 2. This will start Odoo at http://localhost:8069
echo 3. First time setup will take 2-3 minutes
echo.
pause

cd /d "%~dp0odoo-docker"

echo Starting Odoo containers...
docker-compose up -d

echo.
echo ========================================
echo Odoo is starting...
echo.
echo Please wait 2-3 minutes for initialization
echo Then open: http://localhost:8069
echo.
echo To stop Odoo later, run: docker-compose down
echo ========================================
echo.
pause

start http://localhost:8069
