@echo off
echo Starting AI Database Query System...
echo.

cd /d "C:\Users\ASUS\source\repos\AIDatabaseSystem"

echo Installing required packages...
pip install flask pandas pyodbc openpyxl flask-cors
echo.

echo Starting application...
python app.py

pause