@echo off
echo ===================================================
echo Iniciando Proyecto de Sistemas Distribuidos
echo ===================================================

echo.
echo 1. Iniciando Servicio de Sentimientos Local (Puerto 5001)...
start cmd /k "python sentiment_service.py"

echo.
echo 2. Iniciando Servidor Principal Flask API (Puerto 5000)...
start cmd /k "python api_server.py"

echo.
echo 3. Iniciando Cliente Kivy (Frontend)...
start cmd /k "python kivy_app.py"

echo.
echo Todos los servicios estan inicializando en ventanas separadas.
echo.
pause
